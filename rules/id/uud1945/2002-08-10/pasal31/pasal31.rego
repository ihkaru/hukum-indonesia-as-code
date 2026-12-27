# METADATA
# title: Prioritas Anggaran Pendidikan >= 20% APBN/APBD (Pasal 31 ayat 4)
# description: Enforces exact integer floor (edu_budget * 5 >= total_budget) for APBN and APBD education allocation.
# scope: package
# custom:
#   layer: constitution
#   norm_type: enforceable
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 31 ayat (4)"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_31"
#   effective_from: "2002-08-10"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   rounding_policy: exact_cross_multiplication
#   parent_refs: []
#   delegated_to: ["UU Sistem Pendidikan Nasional (Pasal 31 ayat 3)"]
#   mk_rulings: []
package id.uud1945.pasal31

default allowed := false
default decision_status := "insufficient_evidence"

_scope := object.get(input, "budget_scope", null)
_total := object.get(input, "total_budget", null)
_edu := object.get(input, "education_budget", null)

input_errors contains "INPUT_SCOPE" if {
	not _scope in {"apbn", "apbd"}
}

input_errors contains "INPUT_TOTAL" if {
	not is_number(_total)
}

input_errors contains "INPUT_TOTAL_RANGE" if {
	is_number(_total)
	_total <= 0
}

input_errors contains "INPUT_EDU" if {
	not is_number(_edu)
}

input_errors contains "INPUT_EDU_RANGE" if {
	is_number(_edu)
	_edu < 0
}

input_errors contains "INPUT_EDU_GT_TOTAL" if {
	is_number(_edu)
	is_number(_total)
	_total > 0
	_edu > _total
}

input_valid if {
	count(input_errors) == 0
}

# Exact integer cross-multiplication: edu >= 20% of total <=> edu * 5 >= total.
violations contains {"code": "PASAL_31_4_EDU_FLOOR", "severity": "blocking", "norm_type": "enforceable", "reason": "Anggaran pendidikan wajib sekurang-kurangnya dua puluh persen dari total anggaran."} if {
	input_valid
	_edu * 5 < _total
}

decision_status := "non_compliant" if {
	input_valid
	count(violations) > 0
}

decision_status := "compliant" if {
	input_valid
	count(violations) == 0
}

allowed if {
	decision_status == "compliant"
}
