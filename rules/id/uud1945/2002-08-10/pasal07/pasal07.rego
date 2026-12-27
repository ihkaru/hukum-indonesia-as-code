# METADATA
# title: Masa Jabatan Presiden dan Wakil Presiden (Pasal 7)
# description: Enforces 5-year term and maximum 1 reelection in the same office (max 2 terms total).
# scope: package
# custom:
#   layer: constitution
#   norm_type: enforceable
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 7"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_7"
#   effective_from: "1999-10-19"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   parent_refs: []
#   delegated_to: []
#   mk_rulings: []
package id.uud1945.pasal07

default allowed := false
default decision_status := "insufficient_evidence"

_is_int(v) if {
	is_number(v)
	v == floor(v)
}

_office := object.get(input, "office", null)
_prior_terms := object.get(input, "prior_terms_same_office", null)
_proposed_years := object.get(input, "proposed_term_years", null)

input_errors contains "INPUT_OFFICE" if {
	not _office in {"president", "vice_president"}
}

input_errors contains "INPUT_PRIOR_TERMS" if {
	not _is_int(_prior_terms)
}

input_errors contains "INPUT_PRIOR_TERMS_RANGE" if {
	_is_int(_prior_terms)
	_prior_terms < 0
}

input_errors contains "INPUT_PROPOSED_YEARS" if {
	not _is_int(_proposed_years)
}

input_errors contains "INPUT_PROPOSED_YEARS_RANGE" if {
	_is_int(_proposed_years)
	_proposed_years <= 0
}

input_valid if {
	count(input_errors) == 0
}

violations contains {
	"code": "PASAL_7_TERM_LIMIT",
	"severity": "blocking",
	"norm_type": "enforceable",
	"reason": "Kandidat telah menjabat dua kali masa jabatan dalam jabatan yang sama.",
} if {
	input_valid
	_prior_terms >= 2
}

violations contains {
	"code": "PASAL_7_TERM_LENGTH",
	"severity": "blocking",
	"norm_type": "enforceable",
	"reason": "Durasi masa jabatan Presiden/Wakil Presiden harus tepat 5 tahun.",
} if {
	input_valid
	_proposed_years != 5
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
