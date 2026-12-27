package id.uud1945.pasal24c_test

import data.id.uud1945.pasal24c

test_empty_input_fails_closed if {
	not pasal24c.allowed with input as {}
	pasal24c.decision_status == "insufficient_evidence" with input as {}
}

test_valid_mk_review_allowed if {
	pasal24c.allowed with input as {
		"action_kind": "judicial_review_uu",
		"nominations": {"ma": 3, "dpr": 3, "president": 3},
		"holds_concurrent_state_office": false,
	}
}

test_ultra_vires_pp_review_blocked if {
	not pasal24c.allowed with input as {
		"action_kind": "judicial_review_pp",
		"nominations": {"ma": 3, "dpr": 3, "president": 3},
		"holds_concurrent_state_office": false,
	}
}

test_wrong_nomination_balance_blocked if {
	not pasal24c.allowed with input as {
		"action_kind": "judicial_review_uu",
		"nominations": {"ma": 2, "dpr": 4, "president": 3},
		"holds_concurrent_state_office": false,
	}
}
