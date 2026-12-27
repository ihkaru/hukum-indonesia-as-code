# METADATA
# title: Checklist Uji Pembatasan HAM (Pasal 28J ayat 2)
# description: Interpretive non-blocking review flags for statutory HAM limitations (never emits blocking decisions).
# scope: package
# custom:
#   layer: constitution
#   norm_type: interpretive
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 28J"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_28j"
#   effective_from: "2000-08-18"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   parent_refs: []
#   delegated_to: ["UU terkait pembatasan HAM (Pasal 28J ayat 2)"]
#   mk_rulings: []
package id.uud1945.pasal28j

_valid_grounds := {
	"respect_others_rights",
	"moral_considerations",
	"religious_values",
	"security",
	"public_order",
}

review_flags contains {
	"code": "PASAL_28J_2_STATUTORY_BASIS_REVIEW",
	"severity": "review",
	"norm_type": "interpretive",
	"reason": "Pembatasan HAM wajib ditetapkan dengan undang-undang (bukan semata regulasi di bawah UU atau kebijakan internal).",
} if {
	object.get(input, "enacted_by_statute", false) != true
}

review_flags contains {
	"code": "PASAL_28J_2_GROUND_REVIEW",
	"severity": "review",
	"norm_type": "interpretive",
	"reason": "Alasan pembatasan belum dicantumkan atau berada di luar daftar eksplisit Pasal 28J ayat (2); wajib tinjauan ahli hukum.",
} if {
	ground := object.get(input, "stated_ground", "")
	not ground in _valid_grounds
}

review_flags contains {
	"code": "PASAL_28J_2_DEMOCRATIC_SOCIETY_CHECK",
	"severity": "review",
	"norm_type": "interpretive",
	"reason": "Wajib uji proporsionalitas dalam masyarakat demokratis melalui penilai manusia atau yurisprudensi MK.",
} if {
	object.get(input, "proportionality_review_completed", false) != true
}

needs_human_review if {
	count(review_flags) > 0
}
