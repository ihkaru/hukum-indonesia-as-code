package id.uud1945.pasal28j_test

import data.id.uud1945.pasal28j

test_empty_input_triggers_review_flags if {
	pasal28j.needs_human_review with input as {}
	count(pasal28j.review_flags) == 3 with input as {}
}

test_complete_checklist_clears_review_flags if {
	not pasal28j.needs_human_review with input as {
		"enacted_by_statute": true,
		"stated_ground": "public_order",
		"proportionality_review_completed": true,
	}
}

test_non_statute_limitation_flagged if {
	some f in pasal28j.review_flags with input as {
		"enacted_by_statute": false,
		"stated_ground": "security",
		"proportionality_review_completed": true,
	}
	f.code == "PASAL_28J_2_STATUTORY_BASIS_REVIEW"
}
