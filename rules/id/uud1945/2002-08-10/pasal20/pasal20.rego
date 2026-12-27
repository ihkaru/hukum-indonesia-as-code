# METADATA
# title: Pengesahan Otomatis RUU Setelah 30 Hari (Pasal 20 ayat 5)
# description: Evaluates whether a jointly approved bill becomes law automatically after 30 days.
# scope: package
# custom:
#   layer: constitution
#   norm_type: enforceable
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 20 ayat (5)"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_20__ayat_5"
#   effective_from: "2000-08-18"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   parent_refs: []
#   delegated_to: []
#   mk_rulings: []
package id.uud1945.pasal20

default bill_is_law := false
default decision_status := "insufficient_evidence"

_is_int(v) if {
	is_number(v)
	v == floor(v)
}

_jointly_approved := object.get(input, "jointly_approved", null)
_signed := object.get(input, "signed_by_president", null)
_days_elapsed := object.get(input, "days_since_joint_approval", null)

input_errors contains "INPUT_JOINT_APPROVAL" if {
	not is_boolean(_jointly_approved)
}

input_errors contains "INPUT_SIGNED_FLAG" if {
	not is_boolean(_signed)
}

input_errors contains "INPUT_DAYS_ELAPSED" if {
	not _is_int(_days_elapsed)
}

input_errors contains "INPUT_DAYS_RANGE" if {
	_is_int(_days_elapsed)
	_days_elapsed < 0
}

input_valid if {
	count(input_errors) == 0
}

bill_is_law if {
	input_valid
	_jointly_approved == true
	_signed == true
}

bill_is_law if {
	input_valid
	_jointly_approved == true
	_signed == false
	_days_elapsed >= 30
}

must_promulgate if {
	bill_is_law
}

decision_status := "enacted_signed" if {
	input_valid
	_jointly_approved == true
	_signed == true
}

decision_status := "enacted_auto_30d" if {
	input_valid
	_jointly_approved == true
	_signed == false
	_days_elapsed >= 30
}

decision_status := "pending_signature" if {
	input_valid
	_jointly_approved == true
	_signed == false
	_days_elapsed < 30
}

decision_status := "not_approved" if {
	input_valid
	_jointly_approved == false
}
