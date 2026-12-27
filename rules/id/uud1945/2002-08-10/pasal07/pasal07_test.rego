package id.uud1945.pasal07_test

import data.id.uud1945.pasal07

test_empty_input_fails_closed if {
	not pasal07.allowed with input as {}
	pasal07.decision_status == "insufficient_evidence" with input as {}
}

test_first_reelection_allowed if {
	pasal07.allowed with input as {
		"office": "president",
		"prior_terms_same_office": 1,
		"proposed_term_years": 5,
	}
}

test_third_term_same_office_blocked if {
	not pasal07.allowed with input as {
		"office": "president",
		"prior_terms_same_office": 2,
		"proposed_term_years": 5,
	}
}

test_extended_term_length_blocked if {
	not pasal07.allowed with input as {
		"office": "president",
		"prior_terms_same_office": 0,
		"proposed_term_years": 6,
	}
}
