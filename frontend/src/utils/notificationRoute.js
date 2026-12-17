export function getNotificationRoute(item) {
	if (item.reference_document_type === "Attendance") {
		return { name: "AttendanceDashboard" }
	}

	return {
		name: `${item.reference_document_type.replace(/\s+/g, "")}DetailView`,
		params: { id: item.reference_document_name },
	}
}
