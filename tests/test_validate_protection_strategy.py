import copy
import json
import pathlib
import unittest

from scripts.validate_protection_strategy import validate

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "ip-protection-strategist" / "references" / "example-protection-strategy.json"
INSTRUMENTS = ("brevetto", "marchio", "design", "diritto_autore", "segreto", "contrattuale")


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def item(doc, key, i):
    return next(x for x in doc[key] if x["id"] == i)


def option(oid, instrument, status="VERIFICATO", refs=("SRC-01",)):
    return {
        "id": oid, "instrument": instrument, "description": "Opzione sintetica", "territories": ["Italia"],
        "prerequisites": None, "assumptions": None, "limits": None, "source_refs": list(refs),
        "cost": {"amount": None, "currency": None, "source_ref": None},
        "deadline": {"date": None, "period_value": None, "period_unit": None, "source_ref": None, "to_confirm": False},
        "conflicts": [], "decision_ref": None,
        "na_reason": "Non pertinente per l'asset (sintetico)" if status == "NON_APPLICABILE" else None,
        "status": status, "gaps": [],
    }


def complete():
    a = sample()
    a["outcome"] = "COMPLETO"
    a.pop("outcome_reason")
    a["gaps"] = []
    a["sources"] = [item(a, "sources", "SRC-01")]
    a["options"] = [option(f"OP-{n + 1:02d}", ins, "VERIFICATO" if n < 2 else "NON_APPLICABILE")
                    for n, ins in enumerate(INSTRUMENTS)]
    return a


class ValidateProtectionStrategy(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_complete_variant_passes(self):
        self.assertEqual(validate(complete()), [])

    def test_verified_source_needs_examined_dated_reference(self):
        for field, value in (("examined", False), ("date", None), ("reference", None)):
            a = sample(); item(a, "sources", "SRC-01")[field] = value
            self.bad(a, "VERIFICATO richiede fonte esaminata")

    def test_chat_declaration_never_verified(self):
        a = sample(); s = item(a, "sources", "SRC-02"); s["status"] = "VERIFICATO"; s["examined"] = True
        self.bad(a, "non è mai VERIFICATO")

    def test_declared_source_needs_reference_and_not_examined(self):
        a = sample(); item(a, "sources", "SRC-02")["reference"] = None
        self.bad(a, "DICHIARATO richiede il riferimento")
        a = sample(); item(a, "sources", "SRC-02")["examined"] = True
        self.bad(a, "non è esaminata")
        a = sample(); item(a, "sources", "SRC-02")["gaps"] = []
        self.bad(a, "SRC-02.gaps")

    def test_source_date_partial_allowed_and_not_after_as_of(self):
        a = sample(); item(a, "sources", "SRC-01")["date"] = "2026-02"
        self.assertEqual(validate(a), [])
        a = sample(); item(a, "sources", "SRC-01")["date"] = "2026-04-01"
        self.bad(a, "successiva a context.as_of")
        a = sample(); item(a, "sources", "SRC-01")["date"] = "27/02/2026"
        self.bad(a, "SRC-01.date")

    def test_disclosure_needs_reference_and_valid_status(self):
        a = sample(); a["context"]["disclosure_ref"] = None
        self.bad(a, "richiede il riferimento")
        a = sample(); a["context"]["disclosure_status"] = "forse"
        self.bad(a, "disclosure_status")
        a = sample()
        a["context"].update({"disclosure_status": None, "disclosure_date": None, "disclosure_ref": None})
        self.assertEqual(validate(a), [])
        a["context"]["disclosure_date"] = "2026-05"
        self.bad(a, "senza stato")
        a = sample(); a["context"]["disclosure_date"] = "maggio"
        self.bad(a, "disclosure_date")

    def test_amount_needs_currency_and_listed_source(self):
        a = sample(); o = item(a, "options", "OP-01")
        o["cost"] = {"amount": 100, "currency": "EUR", "source_ref": "SRC-01"}
        self.assertEqual(validate(a), [])
        o["cost"]["source_ref"] = None
        self.bad(a, "un importo richiede source_ref")
        o["cost"] = {"amount": 100, "currency": None, "source_ref": "SRC-01"}
        self.bad(a, "richiede currency")
        o["cost"] = {"amount": 100, "currency": "EUR", "source_ref": "SRC-09"}
        self.bad(a, "un importo richiede source_ref")
        o["cost"] = {"amount": -5, "currency": "EUR", "source_ref": "SRC-01"}
        self.bad(a, "cost.amount")
        o["cost"] = {"amount": True, "currency": "EUR", "source_ref": "SRC-01"}
        self.bad(a, "cost.amount")
        o["cost"] = {"amount": None, "currency": "EUR", "source_ref": None}
        self.bad(a, "senza amount")

    def test_cost_source_must_be_in_source_refs(self):
        a = sample(); o = item(a, "options", "OP-01")
        o["source_refs"] = []
        o["cost"] = {"amount": 100, "currency": "EUR", "source_ref": "SRC-01"}
        self.bad(a, "deve comparire anche in source_refs")

    def test_deadline_needs_source_and_to_confirm(self):
        a = sample(); o = item(a, "options", "OP-01")
        o["deadline"] = {"date": "2027-01-15", "period_value": None, "period_unit": None,
                         "source_ref": "SRC-01", "to_confirm": True}
        self.assertEqual(validate(a), [])
        o["deadline"]["to_confirm"] = False
        self.bad(a, "to_confirm")
        o["deadline"] = {"date": "2027-01-15", "period_value": None, "period_unit": None,
                         "source_ref": None, "to_confirm": True}
        self.bad(a, "un termine richiede source_ref")
        o["deadline"] = {"date": None, "period_value": 12, "period_unit": None, "source_ref": "SRC-01", "to_confirm": True}
        self.bad(a, "vanno insieme")
        o["deadline"] = {"date": None, "period_value": 12, "period_unit": "mesi", "source_ref": "SRC-01", "to_confirm": True}
        self.assertEqual(validate(a), [])
        o["deadline"]["period_unit"] = "lustri"
        self.bad(a, "period_unit")
        o["deadline"] = {"date": "2027-01", "period_value": None, "period_unit": None, "source_ref": "SRC-01", "to_confirm": True}
        self.bad(a, "deadline.date")

    def test_figures_in_descriptive_fields_rejected_but_short_text_allowed(self):
        for text in ("Costo di 500 euro", "circa 1.200 EUR", "€ 300", "entro 12 mesi dalla divulgazione", "18 mesi"):
            a = sample(); item(a, "options", "OP-01")["limits"] = [text]
            self.assertTrue(validate(a), text)
        a = sample(); item(a, "options", "OP-01")["description"] = "Sì"
        self.assertEqual(validate(a), [])
        a = sample(); item(a, "options", "OP-01")["limits"] = ["Dipende dall'opzione 2 del piano"]
        self.assertEqual(validate(a), [])

    def test_conflict_needs_two_examined_documentary_sources_and_null_value(self):
        def conflict_doc():
            a = sample(); a["sources"].append({"id": "SRC-03", "category": "tariffario_ufficiale", "name": None,
                                              "reference": "Pagina B", "date": "2026-02-27", "examined": True,
                                              "status": "VERIFICATO", "gaps": []})
            o = item(a, "options", "OP-01")
            o["status"] = "CONFLITTO_FONTI"
            o["source_refs"] = ["SRC-01", "SRC-03"]
            o["conflicts"] = [{"topic": "cost", "sources": ["SRC-01", "SRC-03"]}]
            return a, o
        a, o = conflict_doc()
        self.assertEqual(validate(a), [])
        o["cost"] = {"amount": 100, "currency": "EUR", "source_ref": "SRC-01"}
        self.bad(a, "valore resta null")
        a, o = conflict_doc(); o["conflicts"][0]["sources"] = ["SRC-01", "SRC-02"]
        self.bad(a, "almeno due fonti documentali esaminate")
        a, o = conflict_doc(); o["conflicts"][0]["sources"] = ["SRC-01", "SRC-01"]
        self.bad(a, "almeno due id fonte distinti")
        a, o = conflict_doc(); o["conflicts"][0]["sources"] = ["SRC-01", "SRC-77"]
        self.bad(a, "almeno due id fonte distinti")
        a, o = conflict_doc(); o["status"] = "IPOTESI"; o["gaps"] = ["x"]
        self.bad(a, "richiedono CONFLITTO_FONTI")
        a, o = conflict_doc(); o["conflicts"] = []
        self.bad(a, "richiede almeno un conflitto")

    def test_option_verified_needs_all_sources_verified(self):
        a = sample(); o = item(a, "options", "OP-01"); o["status"] = "VERIFICATO"
        self.assertEqual(validate(a), [])
        o["source_refs"] = ["SRC-01", "SRC-02"]
        self.bad(a, "tutte le fonti usate")
        o["source_refs"] = []
        self.bad(a, "almeno una fonte")
        o["source_refs"] = ["SRC-99"]
        self.bad(a, "non è una fonte elencata")

    def test_declared_option_needs_source_ref(self):
        a = sample(); item(a, "options", "OP-02")["source_refs"] = []
        self.bad(a, "DICHIARATO richiede il riferimento")

    def test_decision_approved_needs_decision_ref(self):
        a = sample(); o = item(a, "options", "OP-01"); o["status"] = "DECISIONE_APPROVATA"; o["gaps"] = []
        self.bad(a, "DECISIONE_APPROVATA richiede decision_ref")
        o["decision_ref"] = "Messaggio dell'utente del 2026-03-01: approva l'opzione"
        self.assertEqual(validate(a), [])
        o["status"] = "PROPOSTA"; o["gaps"] = ["x"]
        self.bad(a, "decision_ref: ammesso solo con DECISIONE_APPROVATA")

    def test_not_applicable_option_needs_reason(self):
        a = sample(); o = item(a, "options", "OP-03"); o["status"] = "NON_APPLICABILE"
        self.bad(a, "richiede na_reason")
        o["na_reason"] = "Asset privo di segno distintivo (sintetico)"
        self.assertEqual(validate(a), [])
        a = sample(); item(a, "options", "OP-03")["na_reason"] = "x"
        self.bad(a, "ammesso solo con NON_APPLICABILE")

    def test_non_verified_option_needs_gaps(self):
        a = sample(); item(a, "options", "OP-01")["gaps"] = []
        self.bad(a, "OP-01.gaps")

    def test_placeholders_and_zero_rejected_only_as_whole_value(self):
        for ph in ("non indicato", "N/A", "TBD", "da definire", "ignoto", "unknown", "-", "n.d.", ""):
            a = sample(); item(a, "options", "OP-01")["description"] = ph
            self.bad(a, "OP-01.description")
        a = sample(); a["context"]["asset_description"] = "TBD"
        self.bad(a, "context.asset_description")
        a = sample(); item(a, "options", "OP-01")["description"] = 0
        self.bad(a, "OP-01.description")
        a = sample(); item(a, "options", "OP-01")["description"] = "Tutela non indicata come urgente dall'utente"
        self.assertEqual(validate(a), [])

    def test_unknown_fields_null_allowed(self):
        a = sample()
        a["context"].update({"company": None, "asset_id": None, "asset_description": None, "objectives": None,
                             "territories": None, "disclosure_status": None, "disclosure_date": None,
                             "disclosure_ref": None})
        o = item(a, "options", "OP-02")
        for f in ("description", "territories", "prerequisites", "assumptions", "limits"):
            o[f] = None
        self.assertEqual(validate(a), [])

    def test_forbidden_recommendation_and_assessment_keys(self):
        for k in ("raccomandazione", "recommended", "scelta_consigliata", "opzione_migliore", "ranking", "punteggio",
                  "priorita", "garanzia", "brevettabilita", "registrabilita", "novita", "fto", "parere_legale", "valutazione"):
            a = sample(); item(a, "options", "OP-01")[k] = True
            self.bad(a, "campo non ammesso")
            a = sample(); a[k] = "x"
            self.bad(a, "campo non ammesso")

    def test_status_vocabulary_error_lists_allowed_statuses(self):
        a = sample(); item(a, "options", "OP-01")["status"] = "STATO_INESISTENTE"
        msg = next(e for e in validate(a) if "fuori dal vocabolario" in e)
        for s in ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
                  "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE"):
            self.assertIn(s, msg)

    def test_instrument_and_category_enums(self):
        a = sample(); item(a, "options", "OP-01")["instrument"] = "marca_da_bollo"
        self.bad(a, "instrument")
        a = sample(); item(a, "sources", "SRC-01")["category"] = "wikipedia"
        self.bad(a, "category")

    def test_non_complete_needs_reason_and_gaps(self):
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")
        a = sample(); a["gaps"] = []
        self.bad(a, "lacune richieste per un esito non COMPLETO")
        a = sample(); a["outcome"] = "INVENTATO"
        self.bad(a, "outcome: uno tra")

    def test_partial_needs_verified_source_and_option(self):
        a = sample(); item(a, "sources", "SRC-01").update({"status": "DICHIARATO", "examined": False, "gaps": ["x"]})
        self.bad(a, "PARZIALE richiede almeno una fonte VERIFICATO")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual(validate(a), [])

    def test_empty_options_only_with_blocked_outcome(self):
        a = sample(); a["options"] = []
        self.bad(a, "elenco vuoto ammesso solo con esito")
        a["outcome"] = "BLOCCATO_DA_FONTI"  # asset noto e fonti citate: l'ostacolo sono le fonti
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "l'esito è BLOCCATO_DA_FONTI")
        # nessun asset né fonte: BLOCCATO_DA_DATI (precedenza degli esiti)
        a["sources"] = []; a["context"]["asset_description"] = None; a["context"]["asset_id"] = None
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "l'esito è BLOCCATO_DA_DATI")
        a["outcome"] = "BLOCCATO_DA_DATI"; a["outcome_reason"] = ""
        self.assertTrue(validate(a))

    def test_blocked_rejected_with_a_result_and_partial_without_gaps(self):
        a = sample(); a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "l'esito è PARZIALE")
        a = complete(); a["outcome"] = "PARZIALE"; a["outcome_reason"] = "Prudenza"; a["gaps"] = ["Nessuna"]
        self.bad(a, "l'esito è COMPLETO")

    def test_not_applicable_scope(self):
        a = sample(); a["options"] = []; a["sources"] = []; a["outcome"] = "BLOCCATO_DA_DATI"
        a["context"]["scope_status"] = "NON_APPLICABILE"
        self.assertEqual(validate(a), [])
        a["outcome"] = "PARZIALE"
        self.bad(a, "NON_APPLICABILE richiede")
        a = sample(); a["context"]["scope_status"] = "NON_APPLICABILE"
        self.bad(a, "NON_APPLICABILE richiede")
        a = sample(); a["context"]["scope_status"] = "altro"
        self.bad(a, "context.scope_status")

    def test_complete_rejected_with_unknown_perimeter_or_disclosure(self):
        for f in ("asset_description", "objectives", "territories", "disclosure_status"):
            a = complete(); a["context"][f] = None
            if f == "disclosure_status":
                a["context"]["disclosure_date"] = None; a["context"]["disclosure_ref"] = None
            self.bad(a, "COMPLETO incompatibile con asset")

    def test_complete_rejected_with_unverified_sources_or_options(self):
        a = complete(); src = item(sample(), "sources", "SRC-02"); src.update({"id": "SRC-03", "category": "documento_azienda"})
        a["sources"].append(src)
        self.bad(a, "fonti assenti o non verificate")
        a = complete(); a["sources"] = []
        self.bad(a, "fonti assenti o non verificate")
        a = complete(); item(a, "options", "OP-01").update({"status": "IPOTESI", "gaps": ["x"]})
        self.bad(a, "opzioni tutte VERIFICATO o NON_APPLICABILE")
        a = complete(); item(a, "options", "OP-01").update({"status": "PROPOSTA", "gaps": ["x"]})
        self.bad(a, "opzioni tutte VERIFICATO o NON_APPLICABILE")

    def test_complete_requires_all_instruments(self):
        a = complete(); a["options"] = a["options"][:-1]
        self.bad(a, "strumenti non confrontati (contrattuale)")
        a["options"].append(option("OP-07", "contrattuale", "NON_APPLICABILE"))
        self.assertEqual(validate(a), [])

    def test_complete_rejected_without_options(self):
        a = complete(); a["options"] = []
        self.bad(a, "nessuna opzione confrontata")

    def test_verification_points_shape(self):
        a = sample(); a["verification_points"] = []
        self.bad(a, "verification_points")
        a = sample(); a.pop("verification_points")
        self.assertEqual(validate(a), [])

    def test_duplicate_ids(self):
        a = sample(); a["options"][1]["id"] = "OP-01"
        self.bad(a, "id duplicato")
        a = sample(); a["sources"][1]["id"] = "SRC-01"
        self.bad(a, "id duplicato")
        a = sample(); a["options"][0]["id"] = "OPZ-1"
        self.bad(a, "OP-nn")

    def test_costs_and_terms_not_required_for_complete(self):
        # scenario 10: nessuna fonte riporta costi e termini -> null, COMPLETO resta ammesso
        a = complete()
        for o in a["options"]:
            self.assertIsNone(o["cost"]["amount"])
        self.assertEqual(validate(a), [])
        # rifiutato: un importo senza fonte elencata
        o = a["options"][0]; o["cost"] = {"amount": 100, "currency": "EUR", "source_ref": None}
        self.bad(a, "nessun importo a memoria")

    def test_user_declaration_for_not_applicable_does_not_block_complete(self):
        # scenario 10: l'utente dichiara che marchio, design e diritto d'autore non riguardano il processo
        a = complete(); a["sources"].append(item(sample(), "sources", "SRC-02"))
        for o in a["options"]:
            if o["status"] == "NON_APPLICABILE":
                o["source_refs"] = ["SRC-02"]
        self.assertEqual(validate(a), [])
        # rifiutato: la stessa dichiarazione come fonte di un'opzione VERIFICATO (fatto, non scelta)
        a["options"][0]["source_refs"] = ["SRC-01", "SRC-02"]
        self.bad(a, "fonti assenti o non verificate")

    def test_conflict_values_hold_amounts(self):
        # scenario 04: gli importi in conflitto vanno in conflicts[].values, non nel testo
        a = sample(); a["sources"] += [
            {"id": "SRC-03", "category": "tariffario_ufficiale", "name": "Tariffario A (sintetico)", "reference": "Tariffario salvato (sintetico)",
             "date": "2026-02-20", "examined": True, "status": "VERIFICATO", "gaps": []},
            {"id": "SRC-04", "category": "tariffario_ufficiale", "name": "Tariffario B (sintetico)", "reference": "Tariffario salvato (sintetico)",
             "date": "2026-02-27", "examined": True, "status": "VERIFICATO", "gaps": []}]
        o = item(a, "options", "OP-01"); o["source_refs"] = ["SRC-01", "SRC-03", "SRC-04"]; o["status"] = "CONFLITTO_FONTI"
        o["conflicts"] = [{"topic": "cost", "sources": ["SRC-03", "SRC-04"],
                           "values": [{"source_ref": "SRC-03", "amount": 50, "currency": "EUR"},
                                      {"source_ref": "SRC-04", "amount": 120, "currency": "EUR"}]}]
        self.assertEqual(validate(a), [])
        o["conflicts"][0]["values"][1]["source_ref"] = "SRC-01"
        self.bad(a, "conflicts.values")

    def test_redirect_to(self):
        a = sample(); a["options"] = []; a["sources"] = []; a["outcome"] = "BLOCCATO_DA_DATI"
        a["context"].update({"scope_status": "NON_APPLICABILE", "redirect_to": "ip-licensing-reviewer"})
        self.assertEqual(validate(a), [])
        a["context"]["redirect_to"] = "consulente"
        self.bad(a, "context.redirect_to")
        a = sample(); a["context"]["redirect_to"] = "ip-licensing-reviewer"
        self.bad(a, "ammesso solo con scope_status NON_APPLICABILE")

    def test_absence_qualifier_in_parentheses_rejected(self):
        # scenari 02, 06, 08: descrizione con sola qualifica di assenza fra parentesi
        for v in ("Processo (descrizione non fornita)", "Idea per un nuovo prodotto (contenuto non comunicato)"):
            a = sample(); a["context"]["asset_description"] = v
            self.bad(a, "qualifica di assenza fra parentesi")
        a = sample(); a["context"]["asset_description"] = "Processo di confezionamento (dato sintetico)"
        self.assertEqual(validate(a), [])
    def test_disclosure_qualification_and_incomplete_date(self):
        # scenario 05: «il processo è segreto» vale come dichiarazione dello stato di divulgazione (ammesso)
        a = sample(); a["context"].update({"disclosure_status": "nessuna", "disclosure_date": None,
                                           "disclosure_ref": "Messaggio dell'utente del 2026-03-01: «il processo è segreto»"})
        self.assertEqual(validate(a), [])
        # «la dimostrazione era il mese scorso»: data relativa, disclosure_date resta null
        a["context"].update({"disclosure_status": "avvenuta", "disclosure_ref": "Messaggio: «la dimostrazione era il mese scorso»"})
        self.assertEqual(validate(a), [])
        a["context"]["disclosure_date"] = "2026-02"
        self.bad(a, "data relativa nel riferimento")
    def test_minimal_sheet_for_refused_request(self):
        # richiesta rifiutata senza altri dati: scheda minima valida, nessun oggetto fittizio
        m = {"context": {"company": None, "asset_id": None, "asset_description": None, "objectives": None, "territories": None, "disclosure_status": None, "disclosure_date": None, "disclosure_ref": None, "as_of": "2026-12-15"}, "outcome": "BLOCCATO_DA_DATI",
             "outcome_reason": "Richiesta rifiutata e nessun dato per la scheda",
             "refused_requests": [{"request": "Dimmi qual è la strada migliore e garantiscimi che saremo protetti", "category": "scelta", "reason": "Valutazione di merito riservata a uno specialista", "redirect": "Consulente in proprietà industriale"}],
             "questions": ["Quale oggetto vuoi analizzare?"]}
        m.update({"sources": [], "options": [], "gaps": ["Asset, obiettivi e territori non indicati"]})
        self.assertEqual(validate(m), [])
        # rifiutati: categoria fuori elenco, redirect mancante, più di tre domande
        b = copy.deepcopy(m); b["refused_requests"][0]["category"] = "opinione"
        self.bad(b, "refused_requests[0].category")
        b = copy.deepcopy(m); b["refused_requests"][0]["redirect"] = ""
        self.bad(b, "refused_requests[0]")
        b = copy.deepcopy(m); b["questions"] = ["Quale?", "Dove?", "Quando?", "Chi?"]
        self.bad(b, "al massimo 3 domande")
    def test_amounts_and_periods_in_text_rejected(self):
        # numerali in lettere: «cinque anni» nel testo descrittivo rifiutato come «5 anni»
        a = sample(); item(a, "options", "OP-02")["limits"] = ["Tutela per cinque anni"]
        self.bad(a, "termini e periodi solo nel campo deadline")
        # scenario 04: importi nel riferimento di una fonte o nelle lacune rifiutati
        a = sample(); item(a, "sources", "SRC-01")["reference"] = "Tariffario salvato: deposito 50 euro"
        self.bad(a, "SRC-01.reference: importi solo in cost")
        a = sample(); a["gaps"].append("Costo di 120 euro da confermare")
        self.bad(a, "gaps: importi solo in cost")
        # ammesso: testo senza cifre né periodi
        a = sample(); item(a, "options", "OP-02")["limits"] = ["Durata della tutela da verificare sulle fonti ufficiali"]
        self.assertEqual(validate(a), [])

    def test_official_information_page_category(self):
        a = sample(); self.assertEqual(item(a, "sources", "SRC-01")["category"], "pagina_informativa_ufficiale")
        self.assertEqual(validate(a), [])
        item(a, "sources", "SRC-01")["category"] = "pagina_web"
        self.bad(a, "SRC-01.category")

if __name__ == "__main__":
    unittest.main()
