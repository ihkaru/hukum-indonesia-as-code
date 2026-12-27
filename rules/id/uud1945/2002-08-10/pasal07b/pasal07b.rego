# METADATA
# title: Prosedur Pemberhentian Presiden dan/atau Wapres (Pasal 7B)
# description: Fail-closed state machine for Pasal 7B impeachment quorums, MK review, deadlines, and right of defense.
# scope: package
# custom:
#   layer: constitution
#   norm_type: enforceable
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 7B"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_7b"
#   effective_from: "2001-11-09"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   rounding_policy: exact_cross_multiplication
#   parent_refs: []
#   delegated_to: []
#   mk_rulings: []
package id.uud1945.pasal07b

default allowed := false
default decision_status := "insufficient_evidence"

_is_int(v) if {
	is_number(v)
	v == floor(v)
}

_dpr := object.get(input, "dpr", {})
_mk := object.get(input, "mk", {})
_mpr := object.get(input, "mpr", {})

_dpr_total := object.get(_dpr, "total_members", null)
_dpr_present := object.get(_dpr, "present", null)
_dpr_yes := object.get(_dpr, "yes_votes", null)
_mk_proven := object.get(_mk, "violation_proven", null)
_mk_days := object.get(_mk, "decision_days", null)
_mpr_days := object.get(_mpr, "session_delay_days", null)
_mpr_total := object.get(_mpr, "total_members", null)
_mpr_present := object.get(_mpr, "present", null)
_mpr_yes := object.get(_mpr, "yes_votes", null)
_defense_given := object.get(_mpr, "defense_opportunity_given", null)

input_errors contains "INPUT_DPR" if {
	not _is_int(_dpr_total)
}

input_errors contains "INPUT_DPR_RANGE" if {
	_is_int(_dpr_total)
	_dpr_total <= 0
}

input_errors contains "INPUT_DPR_PRESENT" if {
	not _is_int(_dpr_present)
}

input_errors contains "INPUT_DPR_YES" if {
	not _is_int(_dpr_yes)
}

input_errors contains "INPUT_MK_PROVEN" if {
	not is_boolean(_mk_proven)
}

input_errors contains "INPUT_MK_DAYS" if {
	not _is_int(_mk_days)
}

input_errors contains "INPUT_MPR_DAYS" if {
	not _is_int(_mpr_days)
}

input_errors contains "INPUT_MPR_TOTAL" if {
	not _is_int(_mpr_total)
}

input_errors contains "INPUT_MPR_RANGE" if {
	_is_int(_mpr_total)
	_mpr_total <= 0
}

input_errors contains "INPUT_MPR_PRESENT" if {
	not _is_int(_mpr_present)
}

input_errors contains "INPUT_MPR_YES" if {
	not _is_int(_mpr_yes)
}

input_errors contains "INPUT_DEFENSE_FLAG" if {
	not is_boolean(_defense_given)
}

input_valid if {
	count(input_errors) == 0
}

# Ayat (3): DPR hadir >= 2/3 & setuju >= 2/3 dari yang hadir.
violations contains {"code": "PASAL_7B_3_DPR_QUORUM", "severity": "blocking", "norm_type": "enforceable", "reason": "Sidang DPR harus dihadiri minimal dua pertiga anggota."} if {
	input_valid
	_dpr_present * 3 < _dpr_total * 2
}

violations contains {"code": "PASAL_7B_3_DPR_VOTES", "severity": "blocking", "norm_type": "enforceable", "reason": "Dukungan DPR minimal dua pertiga anggota yang hadir."} if {
	input_valid
	_dpr_yes * 3 < _dpr_present * 2
}

# Ayat (4) & (5): Putusan MK wajib menyatakan terbukti & paling lama 90 hari.
violations contains {"code": "PASAL_7B_4_MK_DEADLINE", "severity": "blocking", "norm_type": "enforceable", "reason": "Putusan MK melebihi batas paling lama 90 hari."} if {
	input_valid
	_mk_days > 90
}

violations contains {"code": "PASAL_7B_5_MK_NOT_PROVEN", "severity": "fatal", "norm_type": "enforceable", "reason": "MK tidak memutus terbukti melanggar hukum atau tidak memenuhi syarat."} if {
	input_valid
	_mk_proven == false
}

# Ayat (6): Sidang MPR paling lambat 30 hari setelah menerima usul DPR.
violations contains {"code": "PASAL_7B_6_MPR_DEADLINE", "severity": "blocking", "norm_type": "enforceable", "reason": "Sidang MPR melampaui batas 30 hari sejak menerima usul DPR."} if {
	input_valid
	_mpr_days > 30
}

# Ayat (7): Hadir >= 3/4, setuju >= 2/3 hadir, dan kesempatan pembelaan wajib diberikan.
violations contains {"code": "PASAL_7B_7_MPR_QUORUM", "severity": "blocking", "norm_type": "enforceable", "reason": "Rapat paripurna MPR harus dihadiri minimal tiga perempat anggota."} if {
	input_valid
	_mpr_present * 4 < _mpr_total * 3
}

violations contains {"code": "PASAL_7B_7_MPR_VOTES", "severity": "blocking", "norm_type": "enforceable", "reason": "Keputusan MPR memerlukan dukungan minimal dua pertiga anggota yang hadir."} if {
	input_valid
	_mpr_yes * 3 < _mpr_present * 2
}

violations contains {"code": "PASAL_7B_7_DEFENSE_RIGHT", "severity": "fatal", "norm_type": "enforceable", "reason": "Presiden atau Wakil Presiden wajib diberi kesempatan menyampaikan penjelasan."} if {
	input_valid
	_defense_given == false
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
