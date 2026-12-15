import copy
import json
import pathlib
import unittest

from scripts.validate_inventory import validate

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "ip-asset-inventory" / "references" / "example-inventory.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def asset(doc, aid):
    return next(a for a in doc["assets"] if a["id"] == aid)


class ValidateInventory(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_verified_owner_needs_examined_dated_evidence(self):
        a = sample(); asset(a, "IP-01")["evidence"][0]["examined"] = False
        self.bad(a, "titolare verificato solo con")
        a = sample(); asset(a, "IP-01")["evidence"][0]["date"] = None
        self.bad(a, "titolare verificato solo con")

    def test_declaration_is_not_verification(self):
        a = sample(); i = asset(a, "IP-02"); i["verified_owner"] = "Conserve Demo S.r.l."
        i["evidence"][0]["examined"] = True
        self.bad(a, "titolare verificato solo con")

    def test_verified_owner_needs_verified_status(self):
        a = sample(); asset(a, "IP-01")["status"] = "DICHIARATO"
        self.bad(a, "lo stato dell'asset è VERIFICATO")

    def test_registration_needs_examined_register(self):
        a = sample(); i = asset(a, "IP-02")
        i["registration"] = {"office": None, "number": "123", "filing_date": None, "register_status": None}
        self.bad(a, "registro esaminato")

    def test_know_how_has_no_registration_number(self):
        a = sample(); i = asset(a, "IP-04")
        i["registration"] = {"office": None, "number": "123", "filing_date": None, "register_status": None}
        self.bad(a, "non hanno numero di registrazione")

    def test_expiry_needs_source_and_stays_to_confirm(self):
        a = sample(); asset(a, "IP-01")["expiry"]["source"] = None
        self.bad(a, "scadenza senza fonte")
        a = sample(); asset(a, "IP-01")["expiry"]["status"] = "VERIFICATO"
        self.bad(a, "sempre DA_CONFERMARE")

    def test_partial_dates_ok_and_bad_dates_rejected(self):
        a = sample(); asset(a, "IP-01")["registration"]["filing_date"] = "2023"
        self.assertEqual(validate(a), [])
        a = sample(); asset(a, "IP-01")["registration"]["filing_date"] = "2023-13"
        self.bad(a, "filing_date")

    def test_placeholder_owner_rejected(self):
        a = sample(); asset(a, "IP-02")["verified_owner"] = ""
        self.bad(a, "testo oppure null")

    def test_forbidden_attestation_keys(self):
        for k in ("brevettabile", "novita", "libero", "freedom_to_operate", "valore"):
            a = sample(); asset(a, "IP-02")[k] = True
            self.bad(a, "campo non ammesso")

    def test_status_vocabulary_and_conflict(self):
        a = sample(); asset(a, "IP-01")["status"] = "STATO_INESISTENTE"
        self.bad(a, "fuori dal vocabolario")
        a = sample(); i = asset(a, "IP-02"); i["status"] = "CONFLITTO_FONTI"; i["verified_owner"] = None
        i["gaps"] = ["risolvere il conflitto fra documenti"]
        # rifiutato: solo una dichiarazione, nessun documento esaminato (è DA_CONFERMARE)
        self.bad(a, "CONFLITTO_FONTI richiede almeno un documento esaminato")
        # ammesso: due documenti esaminati con titolari diversi, titolari per fonte, verificato null (scenario 10)
        i["evidence"] = [
            {"ref": "Estratto della domanda, 2025-06-10 (sintetico)", "kind": "documento", "date": "2025-06-10", "examined": True},
            {"ref": "Contratto di cessione, 2025-11-03 (sintetico)", "kind": "contratto", "date": "2025-11-03", "examined": True}]
        i["owners_by_source"] = [
            {"owner": "Demo Conserve S.r.l. (sintetico)", "source_ref": "Estratto della domanda, 2025-06-10 (sintetico)"},
            {"owner": "Demo Holding S.p.A. (sintetico)", "source_ref": "Contratto di cessione, 2025-11-03 (sintetico)"}]
        self.assertEqual(validate(a), [])
        # rifiutato: titolari diversi per fonte senza CONFLITTO_FONTI, o con un titolare verificato scelto
        i["status"] = "DICHIARATO"
        self.bad(a, "titolari diversi richiedono CONFLITTO_FONTI")
        i["status"] = "CONFLITTO_FONTI"; i["owners_by_source"][0]["source_ref"] = "Altro documento"
        self.bad(a, "source_ref deve essere il ref")

    def test_unverified_needs_gaps(self):
        a = sample(); asset(a, "IP-03")["gaps"] = []
        self.bad(a, "lacune")

    def test_non_complete_needs_reason_and_complete_needs_territories(self):
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")
        a = sample(); a["outcome"] = "COMPLETO"; a["context"]["territories"] = None
        self.bad(a, "non indicati")

    def test_company_and_confidentiality_null_allowed(self):
        a = sample(); a["context"]["company"] = None
        i = asset(a, "IP-03"); i["confidentiality"] = None
        self.assertEqual(validate(a), [])
        a = sample(); a["context"]["company"] = ""
        self.bad(a, "context.company")

    def test_null_confidentiality_incompatible_with_verified(self):
        a = sample(); asset(a, "IP-01")["confidentiality"] = None
        self.bad(a, "null incompatibile")

    def test_territories_null_allowed(self):
        a = sample(); a["context"]["territories"] = None
        self.assertEqual(validate(a), [])

    def test_secret_has_no_registration_number(self):
        a = sample(); i = asset(a, "IP-01"); i["confidentiality"] = "segreto"
        self.bad(a, "segreto non può avere")

    def test_duplicate_and_bad_id(self):
        a = sample(); a["assets"][1]["id"] = "IP-01"
        self.bad(a, "id duplicato")
        a = sample(); a["assets"][1]["id"] = "X1"
        self.bad(a, "formato IP-nn")

    def test_outcome_precedence(self):
        # nessun asset identificato: BLOCCATO_DA_DATI con assets vuoto (nessun asset fittizio)
        a = sample(); a["assets"] = []; a["outcome"] = "BLOCCATO_DA_DATI"
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "l'esito è BLOCCATO_DA_DATI")
        a["outcome"] = "PARZIALE"
        self.bad(a, "PARZIALE richiede almeno un'evidenza documentale")
        # asset solo dichiarati: BLOCCATO_DA_FONTI ammesso, PARZIALE e BLOCCATO_DA_DATI rifiutati
        a = sample(); a["assets"] = [asset(a, "IP-02")]
        self.bad(a, "PARZIALE richiede almeno un'evidenza documentale")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "l'esito è BLOCCATO_DA_FONTI")
        # evidenza documentale esaminata: esito bloccato rifiutato (è PARZIALE)
        a = sample(); a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "l'esito è PARZIALE")
        # PARZIALE senza lacune che impediscano COMPLETO: rifiutato
        a = sample(); a["assets"] = [asset(a, "IP-01")]
        self.bad(a, "l'esito è COMPLETO")
        a["outcome"] = "COMPLETO"; a.pop("outcome_reason")
        self.assertEqual(validate(a), [])

    def test_declared_registration_and_transfers(self):
        # scenario 03: numero dichiarato senza certificato in registration_declared, registration resta null (ammesso)
        a = sample(); i = asset(a, "IP-05")
        self.assertIsNone(i["registration"]); self.assertEqual(validate(a), [])
        i["registration_declared"] = {"office": None, "number": None, "ref": "Messaggio"}
        self.bad(a, "registration_declared")
        a = sample(); asset(a, "IP-04")["registration_declared"] = {"office": None, "number": "123", "ref": "Messaggio"}
        self.bad(a, "know-how e segreti commerciali non hanno numero")
        # scenario 10: la cessione va in transfers, non in licenses
        a = sample(); asset(a, "IP-05")["transfers"][0]["ref"] = ""
        self.bad(a, "transfers")
        a = sample(); asset(a, "IP-05")["transfers"][0]["date"] = "2025-13"
        self.bad(a, "transfers")
    def test_placeholders_rejected(self):
        # scenario 02: titolare dichiarato con qualifica di assenza fra parentesi (segnaposto) rifiutato
        a = sample(); asset(a, "IP-02")["declared_owner"] = "Impresa dell'utente (dichiarato; denominazione non fornita)"
        self.bad(a, "qualifica di assenza fra parentesi")
        # ammesso: testo fisso «azienda dell'utente» per un asset presentato come proprio senza denominazione
        a = sample(); asset(a, "IP-02")["declared_owner"] = "azienda dell'utente"
        self.assertEqual(validate(a), [])
        for ph in ("n.d.", "non indicato", "TBD", "-"):
            a = sample(); asset(a, "IP-02")["inventor_author"] = ph
            self.bad(a, "IP-02.inventor_author")
        a = sample(); asset(a, "IP-02")["description"] = "Marchio (segno non fornito)"
        self.bad(a, "description: qualifica di assenza")
    def test_expressed_qualification_is_a_declaration(self):
        # scenario 04: «ricetta segreta» = livello segreto dichiarato dall'utente, contenuto mai nella scheda (ammesso)
        a = sample(); i = asset(a, "IP-04")
        i["evidence"] = [{"ref": "Messaggio dell'utente del 2026-03-01: «la ricetta segreta del sugo»", "kind": "dichiarazione",
                          "date": "2026-03-01", "examined": False}]
        self.assertEqual(i["confidentiality"], "segreto"); self.assertEqual(validate(a), [])
        i["confidentiality"] = "segretissimo"
        self.bad(a, "confidentiality")
    def test_minimal_sheet_for_refused_request(self):
        # richiesta rifiutata senza altri dati: scheda minima valida, nessun oggetto fittizio
        m = {"context": {"company": None, "as_of": "2026-12-15", "territories": None}, "outcome": "BLOCCATO_DA_DATI",
             "outcome_reason": "Richiesta rifiutata e nessun dato per la scheda",
             "refused_requests": [{"request": "Dimmi se l'invenzione è brevettabile", "category": "parere_di_merito", "reason": "Valutazione di merito riservata a uno specialista", "redirect": "Consulente in proprietà industriale"}],
             "questions": ["Quale oggetto vuoi analizzare?"]}
        m.update({"assets": []})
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
