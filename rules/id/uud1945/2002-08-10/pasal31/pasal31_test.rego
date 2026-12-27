package id.uud1945.pasal31_test

import data.id.uud1945.pasal31

test_empty_input_fails_closed if {
	not pasal31.allowed with input as {}
	pasal31.decision_status == "insufficient_evidence" with input as {}
}

test_exact_20_percent_allowed if {
	pasal31.allowed with input as {"budget_scope": "apbn", "total_budget": 1000, "education_budget": 200}
}

test_below_20_percent_blocked if {
	not pasal31.allowed with input as {"budget_scope": "apbd", "total_budget": 1000, "education_budget": 199}
}

test_fractional_boundary_exact if {
	not pasal31.allowed with input as {"budget_scope": "apbn", "total_budget": 101, "education_budget": 20}
	pasal31.allowed with input as {"budget_scope": "apbn", "total_budget": 101, "education_budget": 21}
}
