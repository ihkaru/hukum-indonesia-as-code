package id.uud1945.pasal07b_test

import data.id.uud1945.pasal07b

_valid_case := {
	"dpr": {"total_members": 580, "present": 387, "yes_votes": 258},
	"mk": {"violation_proven": true, "decision_days": 90},
	"mpr": {"total_members": 732, "present": 549, "yes_votes": 366, "session_delay_days": 30, "defense_opportunity_given": true},
}

test_empty_input_fails_closed if {
	not pasal07b.allowed with input as {}
	pasal07b.decision_status == "insufficient_evidence" with input as {}
}

test_exact_boundary_pass if {
	pasal07b.allowed with input as _valid_case
}

test_mpr_quorum_short_by_one_fails if {
	inp := object.union(_valid_case, {"mpr": object.union(_valid_case.mpr, {"present": 548})})
	not pasal07b.allowed with input as inp
}

test_missing_defense_right_fails if {
	inp := object.union(_valid_case, {"mpr": object.union(_valid_case.mpr, {"defense_opportunity_given": false})})
	not pasal07b.allowed with input as inp
}

test_mk_deadline_exceeded_fails if {
	inp := object.union(_valid_case, {"mk": object.union(_valid_case.mk, {"decision_days": 91})})
	not pasal07b.allowed with input as inp
}
