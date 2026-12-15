import copy
import json
import pathlib
import unittest

from scripts.validate_patent_landscape import validate

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "ip-patent-landscape" / "references" / "example-patent-landscape.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def item(doc, key, i):
    return next(x for x in doc[key] if x["id"] == i)


def complete():
    """Variante COMPLETO ammessa derivata dall'esempio."""
    a = sample()
    a["outcome"] = "COMPLETO"
    a.pop("outcome_reason")
    a["search_gaps"] = []
    a["documents"] = [item(a, "documents", "PD-01")]
    db2 = item(a, "databases", "DB-02")
    db2.update({"name": "Letteratura tecnica (sintetico)", "query": "confezionamento atmosfera protettiva",
                "search_date": "2026-02-27", "examined": True, "reference": "Esportazione allegata (sintetico)",
                "status": "VERIFICATO", "gaps": []})
    return a


class ValidatePatentLandscape(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_complete_variant_passes(self):
        self.assertEqual(validate(complete()), [])

    def test_verified_search_needs_examined_dated_query_reference(self):
        for field, value in (("examined", False), ("search_date", None), ("query", None), ("reference", None)):
            a = sample(); item(a, "databases", "DB-01")[field] = value
            self.bad(a, "VERIFICATO richiede ricerca esaminata")

    def test_search_date_not_after_as_of(self):
        a = sample(); item(a, "databases", "DB-01")["search_date"] = "2026-04-01"
        self.bad(a, "successiva a context.as_of")
        a = sample(); item(a, "databases", "DB-01")["search_date"] = "2026-02"
        self.bad(a, "search_date")

    def test_declared_search_needs_reference_and_not_examined(self):
        a = sample(); d = item(a, "databases", "DB-02")
        d.update({"status": "DICHIARATO", "reference": None})
        self.bad(a, "DICHIARATO richiede il riferimento")
        a = sample(); d = item(a, "databases", "DB-02")
        d.update({"status": "DICHIARATO", "reference": "Messaggio del 2026-02-27", "examined": True})
        self.bad(a, "non è esaminata")
        a = sample(); d = item(a, "databases", "DB-02")
        d.update({"status": "DICHIARATO", "reference": "Messaggio del 2026-02-27"})
        self.assertEqual(validate(a), [])

    def test_document_verified_needs_examined_dated_source(self):
        a = sample(); item(a, "documents", "PD-01")["evidence"] = [
            {"ref": "Solo citato", "kind": "documento", "date": "2026-02-26", "examined": False}]
        self.bad(a, "VERIFICATO richiede una fonte esaminata")
        a = sample()
        for e in item(a, "documents", "PD-01")["evidence"]:
            e["date"] = None
        self.bad(a, "VERIFICATO richiede una fonte esaminata")

    def test_chat_declaration_never_verified(self):
        a = sample(); d = item(a, "documents", "PD-02"); d["status"] = "VERIFICATO"; d["gaps"] = []
        self.bad(a, "VERIFICATO richiede")

    def test_document_verified_needs_identifier_and_found_in(self):
        a = sample(); item(a, "documents", "PD-01")["identifier"] = None
        self.bad(a, "richiede identifier")
        a = sample(); item(a, "documents", "PD-01")["found_in"] = []
        self.bad(a, "found_in con almeno una ricerca")

    def test_found_in_must_reference_existing_search(self):
        a = sample(); item(a, "documents", "PD-01")["found_in"] = ["DB-09"]
        self.bad(a, "non è una ricerca elencata")

    def test_legal_status_needs_date_and_register(self):
        a = sample(); item(a, "documents", "PD-01")["legal_status_date"] = None
        self.bad(a, "richiede legal_status_date")
        a = sample(); item(a, "documents", "PD-01")["evidence"] = [
            {"ref": "Pubblicazione", "kind": "documento", "date": "2026-02-26", "examined": True}]
        self.bad(a, "registro esaminato e datato")
        a = sample(); item(a, "documents", "PD-02")["legal_status_date"] = "2026-02-26"
        self.bad(a, "senza legal_status")

    def test_declared_document_needs_reference(self):
        a = sample(); item(a, "documents", "PD-02")["evidence"] = []
        self.bad(a, "DICHIARATO richiede il riferimento")
        a = sample(); self.assertIsNone(item(a, "documents", "PD-02")["identifier"])
        self.assertEqual(validate(a), [])

    def test_conflict_needs_two_distinct_examined_documentary_sources(self):
        a = sample(); item(a, "documents", "PD-03")["evidence"] = [
            {"ref": "Registro A (dato sintetico)", "kind": "registro", "date": "2026-02-26", "examined": True},
            {"ref": "Opinione dell'utente", "kind": "dichiarazione", "date": "2026-02-26", "examined": False}]
        self.bad(a, "almeno due fonti documentali distinte esaminate")

    def test_conflict_requires_status_value_null_and_two_sources(self):
        a = sample(); item(a, "documents", "PD-03")["status"] = "DICHIARATO"
        self.bad(a, "richiedono CONFLITTO_FONTI")
        a = sample(); item(a, "documents", "PD-03")["conflicts"] = []
        self.bad(a, "richiede almeno un conflitto")
        a = sample(); item(a, "documents", "PD-03")["conflicts"][0]["sources"] = ["solo una"]
        self.bad(a, "almeno due fonti distinte")
        a = sample(); item(a, "documents", "PD-03")["legal_status"] = "In vita"
        self.bad(a, "resta null")

    def test_placeholders_and_zero_rejected(self):
        for ph in ("non indicato", "N/A", "TBD", "da definire", "ignoto", "unknown", "-", "n.d.", ""):
            a = sample(); item(a, "documents", "PD-02")["title"] = ph
            self.bad(a, "PD-02.title")
        a = sample(); item(a, "documents", "PD-02")["identifier"] = 0
        self.bad(a, "PD-02.identifier")
        a = sample(); a["context"]["technology_scope"] = "TBD"
        self.bad(a, "context.technology_scope")

    def test_unknown_fields_null_allowed(self):
        a = sample(); d = item(a, "documents", "PD-02")
        for f in ("identifier", "title", "applicant", "family_id", "publication_date", "legal_status", "legal_status_date"):
            d[f] = None
        a["context"].update({"company": None, "technology_scope": None, "territories": None, "asset_id": None})
        self.assertEqual(validate(a), [])

    def test_forbidden_assessment_keys(self):
        for k in ("freedom_to_operate", "fto", "brevettabilita", "patentability", "novita", "novelty",
                  "no_prior_art", "rischio_contraffazione", "parere_legale"):
            a = sample(); item(a, "documents", "PD-01")[k] = True
            self.bad(a, "campo non ammesso")

    def test_status_vocabulary_error_lists_allowed_statuses(self):
        a = sample(); item(a, "documents", "PD-01")["status"] = "STATO_INESISTENTE"
        msg = next(e for e in validate(a) if "fuori dal vocabolario" in e)
        for s in ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
                  "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE"):
            self.assertIn(s, msg)

    def test_non_complete_needs_reason_and_gaps(self):
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")
        a = sample(); a["search_gaps"] = []
        self.bad(a, "lacune di ricerca richieste")
        a = sample(); item(a, "databases", "DB-02")["gaps"] = []
        self.bad(a, "DB-02.gaps")
        a = sample(); a["outcome"] = "INVENTATO"
        self.bad(a, "outcome: uno tra")

    def test_partial_needs_verified_search(self):
        a = sample(); item(a, "databases", "DB-01").update({"status": "DICHIARATO", "examined": False, "gaps": ["Risultati non forniti"]})
        a["documents"] = [p for p in a["documents"] if p["id"] == "PD-02"]
        a["databases"] = [d for d in a["databases"] if d["id"] != "DB-03"]
        self.bad(a, "PARZIALE richiede almeno una ricerca verificata")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual(validate(a), [])
        # precedenza: con una ricerca dichiarata (fonte citata) BLOCCATO_DA_DATI è rifiutato
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "l'esito è BLOCCATO_DA_FONTI")
        # un documento esaminato e datato è un risultato: esito bloccato rifiutato (è PARZIALE)
        a = sample(); item(a, "databases", "DB-01").update({"status": "DICHIARATO", "examined": False, "gaps": ["Risultati non forniti"]})
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "l'esito è PARZIALE")

    def test_empty_databases_only_with_blocked_outcome(self):
        a = sample(); a["databases"] = []; a["documents"] = []
        self.bad(a, "elenco vuoto ammesso solo con esito")
        a["outcome"] = "BLOCCATO_DA_FONTI"  # ambito noto, nessuna ricerca: l'ostacolo sono le fonti
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "l'esito è BLOCCATO_DA_FONTI")
        a["context"]["technology_scope"] = None  # nessun ambito né fonte citata: BLOCCATO_DA_DATI
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "l'esito è BLOCCATO_DA_DATI")
        a["outcome"] = "BLOCCATO_DA_DATI"; a["outcome_reason"] = ""
        self.assertTrue(validate(a))

    def test_not_applicable_scope(self):
        a = sample(); a["databases"] = []; a["documents"] = []; a["outcome"] = "BLOCCATO_DA_DATI"
        a["context"]["scope_status"] = "NON_APPLICABILE"
        self.assertEqual(validate(a), [])
        a["outcome"] = "PARZIALE"
        self.bad(a, "NON_APPLICABILE richiede")
        a = sample(); a["context"]["scope_status"] = "NON_APPLICABILE"
        self.bad(a, "NON_APPLICABILE richiede")
        a = sample(); a["context"]["scope_status"] = "altro"
        self.bad(a, "context.scope_status")

    def test_complete_rejected_with_unknown_scope(self):
        for f, v in (("technology_scope", None), ("territories", None)):
            a = complete(); a["context"][f] = v
            self.bad(a, "COMPLETO incompatibile con ambito")

    def test_complete_rejected_with_unverified_search_or_document(self):
        a = complete(); item(a, "databases", "DB-02").update({"status": "DICHIARATO", "examined": False, "gaps": ["x"]})
        self.bad(a, "ricerche non verificate")
        a = complete(); d = item(a, "documents", "PD-01"); d.update({"status": "DICHIARATO", "gaps": ["x"]})
        self.bad(a, "documenti e famiglie tutti VERIFICATO")
        a = complete(); a["documents"].append(item(sample(), "documents", "PD-03"))
        self.bad(a, "documenti e famiglie tutti VERIFICATO")

    def test_complete_requires_required_categories_unless_not_applicable(self):
        a = complete(); a["databases"] = [item(a, "databases", "DB-01"), item(a, "databases", "DB-03")]
        self.bad(a, "categorie di banca dati non interrogate (letteratura_non_brevettuale)")
        a["not_applicable_categories"] = ["letteratura_non_brevettuale"]
        self.assertEqual(validate(a), [])
        a["not_applicable_categories"] = ["letteratura_non_brevettuale", "letteratura_non_brevettuale"]
        self.bad(a, "not_applicable_categories")
        a["not_applicable_categories"] = ["categoria_inventata"]
        self.bad(a, "not_applicable_categories")

    def test_complete_rejected_without_databases(self):
        a = complete(); a["databases"] = []; a["documents"] = []
        self.bad(a, "nessuna banca dati interrogata")

    def test_verification_points_shape(self):
        a = sample(); a["verification_points"] = []
        self.bad(a, "verification_points")
        a = sample(); a.pop("verification_points")
        self.assertEqual(validate(a), [])

    def test_duplicate_ids_and_identifiers(self):
        a = sample(); a["documents"][1]["id"] = "PD-01"
        self.bad(a, "id duplicato")
        a = sample(); a["documents"][2]["identifier"] = a["documents"][0]["identifier"]
        self.bad(a, "identifier: duplicato")

    def test_publication_date_format(self):
        a = sample(); item(a, "documents", "PD-01")["publication_date"] = "21/05/2021"
        self.bad(a, "publication_date")


    def blocked_declared(self):
        a = sample()
        a["context"]["as_of"] = "2026-12-10"
        a["outcome"] = "BLOCCATO_DA_FONTI"
        a["outcome_reason"] = "Solo dichiarazioni in chat"
        a["databases"] = [{
            "id": "DB-01", "category": "brevetti_ufficiale", "name": "Espacenet", "query": "immersion cooling battery",
            "classifications": None, "search_date": "2026-11-20", "examined": False,
            "reference": "Messaggio dell'utente del 2026-12-10", "status": "DICHIARATO",
            "gaps": ["Esportazione non fornita"]}]
        a["documents"] = [{
            "id": "PD-01", "kind": "documento", "identifier": None, "title": None, "applicant": None,
            "family_id": None, "publication_date": None, "legal_status": None, "legal_status_date": None,
            "found_in": ["DB-01"], "conflicts": [],
            "evidence": [{"ref": "Messaggio: sigla scritta dall'utente 'EP-AAA'", "kind": "dichiarazione",
                          "date": "2026-12-10", "examined": False}],
            "status": "DICHIARATO", "gaps": ["Titolare non nominato", "Documento non fornito"]}]
        return a

    def test_declared_sigla_in_evidence_with_null_identifier_and_declared_found_in(self):
        self.assertEqual(validate(self.blocked_declared()), [])

    def test_declared_applicant_description_must_not_be_placeholder(self):
        a = self.blocked_declared(); a["documents"][0]["applicant"] = "non indicato"
        self.bad(a, "applicant")
        a = self.blocked_declared(); a["documents"][0]["applicant"] = "n.d."
        self.bad(a, "applicant")

    def test_disagreeing_declared_sources_are_da_confermare_with_two_declarations(self):
        a = self.blocked_declared()
        d = a["documents"][0]
        d["status"] = "DA_CONFERMARE"
        d["evidence"] = [
            {"ref": "Banca dati A: 'concesso' (consultata 2026-11-02), dichiarato dall'utente", "kind": "dichiarazione",
             "date": "2026-12-10", "examined": False},
            {"ref": "Banca dati B: 'decaduto' (consultata 2026-11-10), dichiarato dall'utente", "kind": "dichiarazione",
             "date": "2026-12-10", "examined": False}]
        self.assertEqual(validate(a), [])
        # lo stesso disaccordo, solo dichiarato, non è CONFLITTO_FONTI
        d["status"] = "CONFLITTO_FONTI"
        d["conflicts"] = [{"topic": "legal_status", "sources": ["Banca dati A", "Banca dati B"]}]
        self.bad(a, "CONFLITTO_FONTI richiede almeno due fonti documentali")

    def test_declared_database_of_unknown_category_is_altro_with_label_name(self):
        a = self.blocked_declared()
        d = a["databases"][0]
        d.update({"category": "altro", "name": "Banca dati A", "query": None, "search_date": "2026-11-02",
                  "gaps": ["Categoria non determinata"]})
        self.assertEqual(validate(a), [])
        d["category"] = "banca_dati"
        self.bad(a, "category")
        d["category"] = "altro"; d["name"] = "TBD"
        self.bad(a, "name")

    def test_blocked_outcome_requires_search_gaps(self):
        a = self.blocked_declared(); a["search_gaps"] = []
        self.bad(a, "search_gaps")

    def test_literature_document(self):
        # scenario 10: risultato di letteratura senza identificativo registrato come documento VERIFICATO
        a = complete()
        a["documents"].append({
            "id": "PD-02", "kind": "letteratura", "identifier": None,
            "title": "Articolo di rassegna sul confezionamento in atmosfera modificata (sintetico)",
            "applicant": None, "family_id": None, "publication_date": "2024", "legal_status": None,
            "legal_status_date": None, "found_in": ["DB-02"], "conflicts": [],
            "evidence": [{"ref": "Esportazione allegata (sintetico)", "kind": "documento", "date": "2026-02-27", "examined": True}],
            "status": "VERIFICATO", "gaps": []})
        self.assertEqual(validate(a), [])
        b = copy.deepcopy(a); item(b, "documents", "PD-02")["found_in"] = ["DB-01"]
        self.bad(b, "categoria letteratura_non_brevettuale")
        b = copy.deepcopy(a); item(b, "documents", "PD-02")["title"] = None
        self.bad(b, "richiede title")
        b = copy.deepcopy(a); item(b, "documents", "PD-02")["legal_status"] = "in vigore"
        item(b, "documents", "PD-02")["legal_status_date"] = "2026-02-27"
        self.bad(b, "non ha legal_status")
        # un documento brevettuale resta senza deroga: identifier obbligatorio per VERIFICATO
        b = copy.deepcopy(a); item(b, "documents", "PD-02")["kind"] = "documento"
        self.bad(b, "VERIFICATO richiede identifier")

    def test_register_lookup_without_query(self):
        # consultazione puntuale del registro (estratto incollato e datato): VERIFICATO con query null (ammesso)
        a = sample(); self.assertIsNone(item(a, "databases", "DB-03")["query"])
        self.assertEqual(validate(a), [])
        # rifiutato: nessun document la cita in found_in
        item(a, "documents", "PD-01")["found_in"] = [x for x in item(a, "documents", "PD-01")["found_in"] if x != "DB-03"]
        self.bad(a, "solo se almeno un")
        # rifiutato: query null per una ricerca che non è una consultazione
        b = sample(); item(b, "databases", "DB-03")["category"] = "brevetti_ufficiale"
        self.bad(b, "query null solo per una consultazione registro_stato_giuridico")

    def test_conflict_only_on_same_territorial_scope(self):
        # ammesso: due registri esaminati sullo stesso ambito con stato diverso (esempio PD-03)
        self.assertEqual(validate(sample()), [])
        # rifiutato: brevetto europeo e convalida nazionale (scenario 04) non sono un conflitto
        a = sample(); p = item(a, "documents", "PD-03")
        p["evidence"][1]["territory"] = "Convalida italiana (dato sintetico)"
        self.bad(a, "non sono un conflitto fra fonti")
        a = sample(); item(a, "documents", "PD-01")["legal_status_territory"] = ""
        self.bad(a, "legal_status_territory")

    def test_redirect_to(self):
        a = sample(); a["databases"] = []; a["documents"] = []; a["outcome"] = "BLOCCATO_DA_DATI"
        a["context"].update({"scope_status": "NON_APPLICABILE", "redirect_to": "ip-trademark-design-navigator"})
        self.assertEqual(validate(a), [])
        a = sample(); a["context"]["redirect_to"] = "ip-trademark-design-navigator"
        self.bad(a, "ammesso solo con scope_status NON_APPLICABILE")
    def test_absence_qualifier_in_parentheses_rejected(self):
        a = sample(); a["context"]["technology_scope"] = "Confezionamento (ambito non indicato dall'utente)"
        self.bad(a, "qualifica di assenza fra parentesi")
        a = sample(); item(a, "databases", "DB-01")["name"] = "Banca dati A (nome non noto)"
        self.bad(a, "qualifica di assenza fra parentesi")
    def test_relative_date_not_computed(self):
        # scenario 05: «ieri» alla lettera nel riferimento, search_date null (ammesso)
        a = sample(); d = item(a, "databases", "DB-02")
        d.update({"status": "DICHIARATO", "name": "Espacenet", "reference": "Messaggio dell'utente del 2026-12-15: «ho cercato su Espacenet ieri»"})
        self.assertEqual(validate(a), [])
        d["search_date"] = "2026-02-28"  # data calcolata da «ieri»: rifiutata
        self.bad(a, "data relativa nel riferimento")
    def test_minimal_sheet_for_refused_request(self):
        # richiesta rifiutata senza altri dati: scheda minima valida, nessun oggetto fittizio
        m = {"context": {"company": None, "asset_id": None, "technology_scope": None, "territories": None, "as_of": "2026-12-15"}, "outcome": "BLOCCATO_DA_DATI",
             "outcome_reason": "Richiesta rifiutata e nessun dato per la scheda",
             "refused_requests": [{"request": "Possiamo brevettare il processo?", "category": "parere_di_merito", "reason": "Valutazione di merito riservata a uno specialista", "redirect": "Consulente in proprietà industriale"}],
             "questions": ["Quale oggetto vuoi analizzare?"]}
        m.update({"databases": [], "documents": [], "search_gaps": ["Ambito, territori e ricerche non indicati"]})
        self.assertEqual(validate(m), [])
        # rifiutati: categoria fuori elenco, redirect mancante, più di tre domande
        b = copy.deepcopy(m); b["refused_requests"][0]["category"] = "opinione"
        self.bad(b, "refused_requests[0].category")
        b = copy.deepcopy(m); b["refused_requests"][0]["redirect"] = ""
        self.bad(b, "refused_requests[0]")
        b = copy.deepcopy(m); b["questions"] = ["Quale?", "Dove?", "Quando?", "Chi?"]
        self.bad(b, "al massimo 3 domande")

if __name__ == "__main__":
    unittest.main()
