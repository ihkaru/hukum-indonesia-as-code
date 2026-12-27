package id.uud1945.pasal20_test

import data.id.uud1945.pasal20

test_empty_input_fails_closed if {
	not pasal20.bill_is_law with input as {}
	pasal20.decision_status == "insufficient_evidence" with input as {}
}

test_unsigned_day_29_still_pending if {
	not pasal20.bill_is_law with input as {
		"jointly_approved": true,
		"signed_by_president": false,
		"days_since_joint_approval": 29,
	}
	pasal20.decision_status == "pending_signature" with input as {
		"jointly_approved": true,
		"signed_by_president": false,
		"days_since_joint_approval": 29,
	}
}

test_unsigned_day_30_becomes_law if {
	pasal20.bill_is_law with input as {
		"jointly_approved": true,
		"signed_by_president": false,
		"days_since_joint_approval": 30,
	}
	pasal20.decision_status == "enacted_auto_30d" with input as {
		"jointly_approved": true,
		"signed_by_president": false,
		"days_since_joint_approval": 30,
	}
}
