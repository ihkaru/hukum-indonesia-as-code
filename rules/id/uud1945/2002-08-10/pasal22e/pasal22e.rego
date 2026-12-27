# METADATA
# title: Asas, Siklus, dan Peserta Pemilihan Umum (Pasal 22E)
# description: Enforces 5-year election cycle, allowed contestant types (party vs individual), and independent KPU.
# scope: package
# custom:
#   layer: constitution
#   norm_type: enforceable
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 22E"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_22e"
#   effective_from: "2001-11-09"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   parent_refs: []
#   delegated_to: ["UU Pemilu (Pasal 22E ayat 6)"]
#   mk_rulings: []
package id.uud1945.pasal22e

default allowed := false
default decision_status := "insufficient_evidence"

_is_int(v) if {
	is_number(v)
	v == floor(v)
}

_cycle := object.get(input, "cycle_years", null)
_chamber := object.get(input, "chamber", null)
_contestant := object.get(input, "contestant_type", null)
_indep := object.get(input, "commission_independent", null)

input_errors contains "INPUT_CYCLE" if {
	not _is_int(_cycle)
}

input_errors contains "INPUT_CHAMBER" if {
	not _chamber in {"dpr", "dprd", "dpd"}
}

input_errors contains "INPUT_CONTESTANT" if {
	not _contestant in {"political_party", "individual"}
}

input_errors contains "INPUT_COMMISSION" if {
	not is_boolean(_indep)
}

input_valid if {
	count(input_errors) == 0
}

violations contains {"code": "PASAL_22E_1_CYCLE", "severity": "blocking", "norm_type": "enforceable", "reason": "Pemilu wajib dilaksanakan setiap 5 tahun sekali."} if {
	input_valid
	_cycle != 5
}

violations contains {"code": "PASAL_22E_3_CONTESTANT_DPR", "severity": "blocking", "norm_type": "enforceable", "reason": "Peserta pemilu DPR atau DPRD harus partai politik."} if {
	input_valid
	_chamber in {"dpr", "dprd"}
	_contestant != "political_party"
}

violations contains {"code": "PASAL_22E_4_CONTESTANT_DPD", "severity": "blocking", "norm_type": "enforceable", "reason": "Peserta pemilu DPD harus perseorangan."} if {
	input_valid
	_chamber == "dpd"
	_contestant != "individual"
}

violations contains {"code": "PASAL_22E_5_INDEPENDENT_KPU", "severity": "fatal", "norm_type": "enforceable", "reason": "Penyelenggara pemilu wajib bersifat nasional, tetap, dan mandiri."} if {
	input_valid
	_indep == false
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
