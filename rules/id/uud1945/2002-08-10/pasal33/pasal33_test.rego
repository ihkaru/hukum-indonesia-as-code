package id.uud1945.pasal33_test

import data.id.uud1945.pasal33

test_empty_input_flags_missing_assessments if {
	pasal33.needs_human_review with input as {}
	count(pasal33.review_flags) == 2 with input as {}
}

test_natural_resource_policy_without_control_assessment_flagged if {
	some f in pasal33.review_flags with input as {
		"touches_essential_sector_or_natural_resource": true,
		"state_control_assessment_documented": false,
		"sustainability_assessment_documented": true,
		"implementing_statute_uri": "/akn/id/act/uu/example",
	}
	f.code == "PASAL_33_2_PUBLIC_CONTROL_REVIEW"
}

test_complete_assessments_clear_flags if {
	not pasal33.needs_human_review with input as {
		"touches_essential_sector_or_natural_resource": true,
		"state_control_assessment_documented": true,
		"sustainability_assessment_documented": true,
		"implementing_statute_uri": "/akn/id/act/uu/example",
	}
}
