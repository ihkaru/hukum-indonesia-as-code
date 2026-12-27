# METADATA
# title: Pengubah Konstitusi & Invariant NKRI (Pasal 37)
# description: Fail-closed OPA/Rego 1.0 policy enforcing Pasal 37 quorums and NKRI unamendable invariant.
# scope: package
# custom:
#   layer: constitution
#   norm_type: enforceable
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 37"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_37"
#   effective_from: "2002-08-10"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   rounding_policy: ceil_half_plus_one
#   parent_refs: []
#   delegated_to: []
#   mk_rulings: []
package id.uud1945.pasal37

default allowed := false
default decision_status := "insufficient_evidence"
default _source_ref := "unannotated_source"

_source_ref := refs[0] if {
	refs := [entry.annotations.custom.source |
		some entry in rego.metadata.chain()
		entry.annotations.custom.source
	]
	count(refs) > 0
}

_is_int(v) if {
	is_number(v)
	v == floor(v)
}

_mpr_total := object.get(object.get(input, "mpr", {}), "total_members", null)
_proposers := object.get(object.get(input, "proposal", {}), "proposers", null)
_present := object.get(object.get(input, "session", {}), "present", null)
_yes_votes := object.get(object.get(input, "session", {}), "yes_votes", null)
_unitary := object.get(object.get(input, "proposal", {}), "changes_unitary_state", null)

input_errors contains "INPUT_TOTAL_MEMBERS" if {
	not _is_int(_mpr_total)
}

input_errors contains "INPUT_TOTAL_MEMBERS_RANGE" if {
	_is_int(_mpr_total)
	_mpr_total <= 0
}

input_errors contains "INPUT_UNITARY_FLAG" if {
	not is_boolean(_unitary)
}

input_errors contains "INPUT_PROPOSERS" if {
	not _is_int(_proposers)
}

input_errors contains "INPUT_PROPOSERS_RANGE" if {
	_is_int(_proposers)
	_is_int(_mpr_total)
	_mpr_total > 0
	_proposers < 0
}

input_errors contains "INPUT_PROPOSERS_RANGE" if {
	_is_int(_proposers)
	_is_int(_mpr_total)
	_mpr_total > 0
	_proposers > _mpr_total
}

input_errors contains "INPUT_PRESENT" if {
	not _is_int(_present)
}

input_errors contains "INPUT_PRESENT_RANGE" if {
	_is_int(_present)
	_is_int(_mpr_total)
	_mpr_total > 0
	_present < 0
}

input_errors contains "INPUT_PRESENT_RANGE" if {
	_is_int(_present)
	_is_int(_mpr_total)
	_mpr_total > 0
	_present > _mpr_total
}

input_errors contains "INPUT_YES_VOTES" if {
	not _is_int(_yes_votes)
}

input_errors contains "INPUT_YES_VOTES_RANGE" if {
	_is_int(_yes_votes)
	_is_int(_present)
	_present >= 0
	_yes_votes < 0
}

input_errors contains "INPUT_YES_VOTES_RANGE" if {
	_is_int(_yes_votes)
	_is_int(_present)
	_present >= 0
	_yes_votes > _present
}

input_valid if {
	count(input_errors) == 0
}

violations contains _viol("PASAL_37_5", "fatal", "Bentuk NKRI tidak dapat dilakukan perubahan.") if {
	input_valid
	_unitary == true
}

violations contains _viol("PASAL_37_1", "blocking", "Usul perubahan harus >= 1/3 jumlah anggota MPR.") if {
	input_valid
	_proposers * 3 < _mpr_total
}

violations contains _viol("PASAL_37_3", "blocking", "Sidang perubahan harus dihadiri >= 2/3 jumlah anggota MPR.") if {
	input_valid
	_present * 3 < _mpr_total * 2
}

violations contains _viol("PASAL_37_4", "blocking", "Putusan memerlukan >= 50% + 1 dari seluruh anggota MPR (ceil_half_plus_one).") if {
	input_valid
	_yes_votes * 2 < _mpr_total + 2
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

_viol(code, severity, reason) := {
	"code": code,
	"severity": severity,
	"norm_type": "enforceable",
	"ref": _source_ref,
	"reason": reason,
}
