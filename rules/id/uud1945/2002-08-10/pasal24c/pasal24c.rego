# METADATA
# title: Kewenangan dan Komposisi Mahkamah Konstitusi (Pasal 24C)
# description: Detects ultra vires MK jurisdiction claims and enforces 9-judge (3 MA + 3 DPR + 3 President) composition.
# scope: package
# custom:
#   layer: constitution
#   norm_type: enforceable
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 24C"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_24c"
#   effective_from: "2001-11-09"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   parent_refs: []
#   delegated_to: ["UU Mahkamah Konstitusi (Pasal 24C ayat 6)"]
#   mk_rulings: []
package id.uud1945.pasal24c

default allowed := false
default decision_status := "insufficient_evidence"

_valid_actions := {
	"judicial_review_uu",
	"state_institution_dispute",
	"party_dissolution",
	"election_dispute",
	"impeachment_opinion",
}

_is_int(v) if {
	is_number(v)
	v == floor(v)
}

_action := object.get(input, "action_kind", null)
_ma := object.get(object.get(input, "nominations", {}), "ma", null)
_dpr := object.get(object.get(input, "nominations", {}), "dpr", null)
_pres := object.get(object.get(input, "nominations", {}), "president", null)
_concurrent := object.get(input, "holds_concurrent_state_office", null)

input_errors contains "INPUT_ACTION" if {
	not is_string(_action)
}

input_errors contains "INPUT_NOM_MA" if {
	not _is_int(_ma)
}

input_errors contains "INPUT_NOM_DPR" if {
	not _is_int(_dpr)
}

input_errors contains "INPUT_NOM_PRES" if {
	not _is_int(_pres)
}

input_errors contains "INPUT_CONCURRENT" if {
	not is_boolean(_concurrent)
}

input_valid if {
	count(input_errors) == 0
}

violations contains {"code": "PASAL_24C_1_ULTRA_VIRES", "severity": "fatal", "norm_type": "enforceable", "reason": "Tindakan berada di luar kewenangan konstitusional MK (Pasal 24C ayat 1–2)."} if {
	input_valid
	not _action in _valid_actions
}

violations contains {"code": "PASAL_24C_3_COMPOSITION", "severity": "blocking", "norm_type": "enforceable", "reason": "Komposisi hakim konstitusi wajib tepat 9 orang: 3 MA, 3 DPR, dan 3 Presiden."} if {
	input_valid
	[_ma, _dpr, _pres] != [3, 3, 3]
}

violations contains {"code": "PASAL_24C_5_CONCURRENT_OFFICE", "severity": "blocking", "norm_type": "enforceable", "reason": "Hakim konstitusi dilarang merangkap sebagai pejabat negara."} if {
	input_valid
	_concurrent == true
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
