# METADATA
# title: Checklist Penguasaan Negara & Demokrasi Ekonomi (Pasal 33)
# description: Interpretive review flags for state-control, public prosperity, and sustainability principles (never blocking).
# scope: package
# custom:
#   layer: constitution
#   norm_type: interpretive
#   source: "UUD NRI 1945 (Perubahan Keempat, 2002) - Pasal 33"
#   source_uri: "/akn/id/act/uud1945/1945-08-18/ind@2002-08-10#pasal_33"
#   effective_from: "2002-08-10"
#   effective_to: null
#   status: active
#   review_status: draft
#   last_verified_at: "2026-12-28"
#   parent_refs: []
#   delegated_to: ["UU pelaksanaan Pasal 33 ayat (5)"]
#   mk_rulings: []
package id.uud1945.pasal33

review_flags contains {
	"code": "PASAL_33_2_PUBLIC_CONTROL_REVIEW",
	"severity": "review",
	"norm_type": "interpretive",
	"reason": "Kebijakan terkait cabang produksi penting wajib ditinjau aspek penguasaan negara oleh ahli hukum/MK.",
} if {
	object.get(input, "touches_essential_sector_or_natural_resource", false) == true
	object.get(input, "state_control_assessment_documented", false) != true
}

review_flags contains {
	"code": "PASAL_33_4_SUSTAINABILITY_REVIEW",
	"severity": "review",
	"norm_type": "interpretive",
	"reason": "Kebijakan ekonomi nasional wajib menyertakan tinjauan prinsip efisiensi berkeadilan, berkelanjutan, dan berwawasan lingkungan.",
} if {
	object.get(input, "sustainability_assessment_documented", false) != true
}

review_flags contains {
	"code": "PASAL_33_5_DELEGATION_MISSING",
	"severity": "review",
	"norm_type": "interpretive",
	"reason": "Dasar undang-undang pelaksanaan Pasal 33 ayat (5) belum dicantumkan.",
} if {
	not is_string(object.get(input, "implementing_statute_uri", null))
}

needs_human_review if {
	count(review_flags) > 0
}
