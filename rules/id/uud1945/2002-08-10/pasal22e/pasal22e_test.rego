package id.uud1945.pasal22e_test

import data.id.uud1945.pasal22e

test_empty_input_fails_closed if {
	not pasal22e.allowed with input as {}
	pasal22e.decision_status == "insufficient_evidence" with input as {}
}

test_dpd_individual_allowed if {
	pasal22e.allowed with input as {"cycle_years": 5, "chamber": "dpd", "contestant_type": "individual", "commission_independent": true}
}

test_dpd_party_blocked if {
	not pasal22e.allowed with input as {"cycle_years": 5, "chamber": "dpd", "contestant_type": "political_party", "commission_independent": true}
}

test_six_year_cycle_blocked if {
	not pasal22e.allowed with input as {"cycle_years": 6, "chamber": "dpr", "contestant_type": "political_party", "commission_independent": true}
}
