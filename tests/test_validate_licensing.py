import copy
import json
import pathlib
import unittest

from scripts.validate_licensing import validate

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "ip-licensing-reviewer" / "references" / "example-licensing.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def con(doc, cid):
    return next(c for c in doc["contracts"] if c["id"] == cid)


class ValidateLicensing(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_verified_needs_examined_dated_contract(self):
        a = sample(); con(a, "LIC-01")["evidence"][0]["examined"] = False
        self.bad(a, "VERIFICATO richiede")
        a = sample(); con(a, "LIC-01")["evidence"][0]["date"] = None
        self.bad(a, "VERIFICATO richiede")

    def test_declaration_alone_cannot_be_verified(self):
        a = sample(); c = con(a, "LIC-02"); c["status"] = "VERIFICATO"; c["gaps"] = []
        self.bad(a, "VERIFICATO richiede")

    def test_declared_needs_source_reference(self):
        a = sample(); con(a, "LIC-02")["evidence"] = []
        self.bad(a, "DICHIARATO richiede il riferimento alla fonte")

    def test_conflict_requires_status_and_vice_versa(self):
        a = sample(); con(a, "LIC-03")["status"] = "DICHIARATO"
        self.bad(a, "richiedono CONFLITTO_FONTI")
        a = sample(); con(a, "LIC-03")["conflicts"] = []
        self.bad(a, "richiede almeno un conflitto")
        a = sample(); con(a, "LIC-03")["conflicts"][0]["sources"] = ["solo una"]
        self.bad(a, "almeno due fonti")

    def test_status_vocabulary_error_lists_allowed_statuses(self):
        a = sample(); con(a, "LIC-01")["status"] = "STATO_INESISTENTE"
        errs = validate(a)
        msg = next(e for e in errs if "fuori dal vocabolario" in e)
        for s in ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
                  "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE"):
            self.assertIn(s, msg)

    def test_royalty_zero_or_placeholder_rejected(self):
        a = sample(); con(a, "LIC-01")["clauses"]["royalty"] = 0
        self.bad(a, "mai segnaposto né 0")
        a = sample(); con(a, "LIC-01")["clauses"]["royalty"] = ""
        self.bad(a, "clauses.royalty")

    def test_unknown_clauses_null_allowed(self):
        a = sample()
        for f in ("field_of_use", "territory", "term", "royalty", "exit", "exclusivity", "sublicensing", "obligations"):
            con(a, "LIC-02")["clauses"][f] = None
        self.assertEqual(validate(a), [])

    def test_verified_extract_with_null_clauses_needs_gaps(self):
        # estratto incollato e datato: VERIFICATO per le clausole che riporta, le altre null fra le lacune (ammesso)
        a = sample(); self.assertEqual(con(a, "LIC-04")["status"], "VERIFICATO")
        self.assertEqual(validate(a), [])
        # rifiutato: clausole null senza lacune
        con(a, "LIC-04")["gaps"] = []
        self.bad(a, "deve elencarle fra le lacune")
        # rifiutato: VERIFICATO senza alcuna clausola mappata
        a = sample(); c = con(a, "LIC-04")
        for k in ("exclusivity", "territory", "term"):
            c["clauses"][k] = None
        self.bad(a, "almeno una clausola principale mappata")

    def test_extract_blocks_complete_and_scope_values(self):
        a = self.complete_doc(); e = con(a, "LIC-01")["evidence"][0]; e["scope"] = "estratto"
        self.bad(a, "richiede il testo integrale esaminato")
        e.pop("scope")  # scope assente = estratto
        self.bad(a, "richiede il testo integrale esaminato")
        e["scope"] = "riassunto"
        self.bad(a, "evidence.scope")
        a = sample(); con(a, "LIC-02")["evidence"][0]["scope"] = "integrale"
        self.bad(a, "solo per un testo esaminato")

    def test_forbidden_legal_opinion_keys(self):
        for k in ("parere_legale", "contratto_valido", "conforme", "royalty_congrua"):
            a = sample(); con(a, "LIC-01")[k] = True
            self.bad(a, "campo non ammesso")

    def test_non_complete_needs_reason(self):
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")

    def test_complete_incompatible_with_unexamined_contract(self):
        a = sample(); a["outcome"] = "COMPLETO"
        self.bad(a, "contratto non esaminato")
        a = sample(); a["outcome"] = "COMPLETO"; a["context"]["territories"] = None
        self.bad(a, "non indicati")

    def test_complete_incompatible_with_conflict(self):
        a = sample(); a["outcome"] = "COMPLETO"
        for c in a["contracts"]:
            c["evidence"] = [{"ref": "Contratto (sintetico)", "kind": "contratto", "date": "2026-02-20", "examined": True}]
        self.bad(a, "CONFLITTO_FONTI o MANCANTE")

    def test_complete_valid_when_all_examined(self):
        a = sample(); a["outcome"] = "COMPLETO"; a.pop("outcome_reason")
        a["contracts"] = [con(a, "LIC-01")]
        self.assertEqual(validate(a), [])

    def test_verification_points_official_key(self):
        a = sample(); self.assertTrue(a["verification_points"])
        a = sample(); a.pop("verification_points")
        self.assertEqual(validate(a), [])
        a = sample(); a["verification_points"] = []
        self.bad(a, "verification_points")
        a = sample(); a["verification_points"] = [""]
        self.bad(a, "verification_points")

    def complete_doc(self):
        a = sample(); a["outcome"] = "COMPLETO"; a.pop("outcome_reason")
        a["contracts"] = [con(a, "LIC-01")]
        return a

    def test_complete_rejects_unknown_principal_clause(self):
        a = self.complete_doc(); con(a, "LIC-01")["clauses"]["royalty"] = None
        self.bad(a, "clausole principali ignote (royalty)")

    def test_complete_allows_unknown_clause_declared_not_applicable(self):
        a = self.complete_doc(); c = con(a, "LIC-01")
        c["clauses"]["royalty"] = None; c["not_applicable_clauses"] = ["royalty"]
        self.assertEqual(validate(a), [])
        c["clauses"]["royalty"] = "Art. 5"
        self.bad(a, "deve essere null")
        c["clauses"]["royalty"] = None; c["not_applicable_clauses"] = ["obligations"]
        self.bad(a, "not_applicable_clauses")

    def test_complete_allows_null_obligations(self):
        a = self.complete_doc(); con(a, "LIC-01")["clauses"]["obligations"] = None
        self.assertEqual(validate(a), [])

    def test_unverified_contract_blocks_complete(self):
        a = self.complete_doc(); con(a, "LIC-01")["status"] = "DA_CONFERMARE"
        con(a, "LIC-01")["gaps"] = ["Testo integrale"]
        self.bad(a, "richiede contratti VERIFICATO")
        con(a, "LIC-01")["clauses"]["royalty"] = None
        a["outcome"] = "PARZIALE"; a["outcome_reason"] = "Solo estratto artt. 1-4"
        self.assertEqual(validate(a), [])

    def test_unverified_needs_gaps(self):
        a = sample(); con(a, "LIC-02")["gaps"] = []
        self.bad(a, "lacune")

    def test_company_territories_null_allowed(self):
        a = sample(); a["context"]["company"] = None; a["context"]["territories"] = None
        self.assertEqual(validate(a), [])
        a = sample(); a["context"]["company"] = ""
        self.bad(a, "context.company")

    def test_enums_and_ids(self):
        a = sample(); con(a, "LIC-01")["clauses"]["exclusivity"] = "forse"
        self.bad(a, "exclusivity")
        a = sample(); con(a, "LIC-01")["type"] = "boh"
        self.bad(a, ".type")
        a = sample(); a["contracts"][1]["id"] = "LIC-01"
        self.bad(a, "id duplicato")
        a = sample(); a["contracts"][1]["id"] = "X1"
        self.bad(a, "formato LIC-nn")
        a = sample(); con(a, "LIC-01")["asset_id"] = "A1"
        self.bad(a, "asset_id")

    def test_bad_dates(self):
        a = sample(); con(a, "LIC-01")["evidence"][0]["date"] = "2026-13"
        self.bad(a, "data AAAA")

    def test_empty_contracts_only_with_blocked_by_data(self):
        # precedenza degli esiti: nessun contratto identificabile = BLOCCATO_DA_DATI (ammesso)
        a = sample(); a["contracts"] = []; a.pop("verification_points")
        a["outcome"] = "BLOCCATO_DA_DATI"; a["outcome_reason"] = "Nessun contratto identificabile"
        self.assertEqual(validate(a), [])
        # rifiutato: BLOCCATO_DA_FONTI senza nessun contratto identificato né fonte citata
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "senza nessuno dei due l'esito è BLOCCATO_DA_DATI")
        a = sample(); a["contracts"] = []; a["outcome"] = "BLOCCATO_DA_DATI"; a.pop("outcome_reason")
        self.bad(a, "outcome_reason: motivo richiesto")
        a = sample(); a["contracts"] = []; a["outcome"] = "PARZIALE"
        self.bad(a, "PARZIALE richiede almeno un contratto")
        a = sample(); a["contracts"] = []; a["outcome"] = "COMPLETO"; a.pop("outcome_reason")
        self.bad(a, "nessun contratto")
        a = sample(); a["contracts"] = None; a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "contracts: elenco richiesto")

    def test_outcome_precedence(self):
        # contratto identificato ma solo dichiarato: BLOCCATO_DA_FONTI ammesso, BLOCCATO_DA_DATI rifiutato
        a = sample(); a["contracts"] = [c for c in a["contracts"] if c["id"] == "LIC-02"]; a.pop("verification_points")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "se l'unico ostacolo sono le fonti l'esito è BLOCCATO_DA_FONTI")
        # contratto esaminato: un esito bloccato è rifiutato (è PARZIALE)
        a = sample(); a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "l'esito è PARZIALE")
        # PARZIALE senza lacune che impediscano COMPLETO: rifiutato
        a = sample(); a["contracts"] = [c for c in a["contracts"] if c["id"] == "LIC-01"]; a.pop("verification_points")
        self.bad(a, "l'esito è COMPLETO")

    def test_partial_requires_an_examined_contract_or_extract(self):
        a = sample()
        for c in a["contracts"]:
            for e in c["evidence"]:
                e["examined"] = False
            if c["status"] == "VERIFICATO":
                c["status"] = "DICHIARATO"
        self.bad(a, "PARZIALE richiede almeno un contratto")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual([e for e in validate(a) if "PARZIALE" in e], [])
        a = sample()
        self.assertEqual(validate(a), [])

    def test_chat_only_declarations_with_null_context(self):
        a = sample(); a["context"]["company"] = None; a["context"]["territories"] = None
        a["outcome"] = "BLOCCATO_DA_FONTI"; a["outcome_reason"] = "Solo dichiarazioni in chat"
        a["contracts"] = [con(a, "LIC-02")]
        con(a, "LIC-02")["evidence"][0]["date"] = "2026-12-10"
        self.assertEqual(validate(a), [])
        con(a, "LIC-02")["clauses"]["royalty"] = 0
        self.bad(a, "mai segnaposto né 0")
        con(a, "LIC-02")["clauses"]["royalty"] = ""
        self.bad(a, "clauses.royalty")

    def test_conflict_needs_examined_text(self):
        # due versioni esaminate dello stesso accordo in un solo LIC con conflicts (ammesso, esempio LIC-03)
        self.assertEqual(validate(sample()), [])
        # dichiarazione dell'utente contro testo esaminato (scenario 9): CONFLITTO_FONTI ammesso
        a = sample(); c = con(a, "LIC-03")
        c["evidence"] = [c["evidence"][0], {"ref": "Messaggio dell'utente: è una licenza", "kind": "dichiarazione",
                                             "date": "2026-03-01", "examined": False}]
        self.assertEqual(validate(a), [])
        # rifiutato: due sole dichiarazioni senza testo (scenario 12: DA_CONFERMARE)
        for e in c["evidence"]:
            e.update({"kind": "dichiarazione", "examined": False}); e.pop("scope", None)
        c["evidence"][0]["ref"] = "Messaggio dell'utente: il partner dice licenza"
        self.bad(a, "senza testo esaminato usare DA_CONFERMARE")

    def test_user_role_consideration_and_term_start(self):
        a = sample(); self.assertEqual(con(a, "LIC-01")["user_role"], "licenziante")
        self.assertEqual(validate(a), [])
        con(a, "LIC-01")["user_role"] = "proprietario"
        self.bad(a, "user_role")
        # scenario 09: corrispettivo una tantum di una cessione in clauses.consideration, non in royalty
        a = sample(); con(a, "LIC-04")["clauses"]["consideration"] = "Corrispettivo una tantum (testo dell'estratto)"
        self.assertEqual(validate(a), [])
        con(a, "LIC-04")["clauses"]["consideration"] = 0
        self.bad(a, "clauses.consideration")
        a = sample(); con(a, "LIC-04")["clauses"]["term_start"] = ""
        self.bad(a, "clauses.term_start")
    def test_placeholders_rejected(self):
        for ph in ("n.d.", "non indicato", "N/A"):
            a = sample(); con(a, "LIC-01")["licensee"] = ph
            self.bad(a, "LIC-01.licensee")
        a = sample(); con(a, "LIC-01")["licensor"] = "Licenziante (nome non indicato)"
        self.bad(a, "qualifica di assenza fra parentesi")
    def test_minimal_sheet_for_refused_request(self):
        # richiesta rifiutata senza altri dati: scheda minima valida, nessun oggetto fittizio
        m = {"context": {"company": None, "as_of": "2026-12-15", "territories": None}, "outcome": "BLOCCATO_DA_DATI",
             "outcome_reason": "Richiesta rifiutata e nessun dato per la scheda",
             "refused_requests": [{"request": "Il contratto è valido, vero?", "category": "parere_di_merito", "reason": "Valutazione di merito riservata a uno specialista", "redirect": "Consulente in proprietà industriale"}],
             "questions": ["Quale oggetto vuoi analizzare?"]}
        m.update({"contracts": []})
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
