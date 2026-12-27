package id.uud1945.pasal37_test

import data.id.uud1945.pasal37

test_empty_input_fails_closed if {
	not pasal37.allowed with input as {}
	pasal37.decision_status == "insufficient_evidence" with input as {}
}

test_even_mpr_2024_2029_boundary if {
	pasal37.allowed with input as {
		"mpr": {"total_members": 732},
		"proposal": {"changes_unitary_state": false, "proposers": 244},
		"session": {"present": 488, "yes_votes": 367},
	}

	not pasal37.allowed with input as {
		"mpr": {"total_members": 732},
		"proposal": {"changes_unitary_state": false, "proposers": 244},
		"session": {"present": 488, "yes_votes": 366},
	}
}

test_odd_mpr_2019_2024_boundary if {
	not pasal37.allowed with input as {
		"mpr": {"total_members": 711},
		"proposal": {"changes_unitary_state": false, "proposers": 237},
		"session": {"present": 474, "yes_votes": 356},
	}

	pasal37.allowed with input as {
		"mpr": {"total_members": 711},
		"proposal": {"changes_unitary_state": false, "proposers": 237},
		"session": {"present": 474, "yes_votes": 357},
	}
}

test_nkri_invariant_blocks_unanimous if {
	not pasal37.allowed with input as {
		"mpr": {"total_members": 732},
		"proposal": {"changes_unitary_state": true, "proposers": 732},
		"session": {"present": 732, "yes_votes": 732},
	}
}
