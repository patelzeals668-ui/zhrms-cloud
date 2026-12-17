import assert from "node:assert/strict"
import test from "node:test"

async function loadNotificationRoute() {
	try {
		return await import("../src/utils/notificationRoute.js")
	} catch {
		assert.fail("Attendance notification routing must be implemented.")
	}
}

test("attendance notifications open the employee attendance dashboard", async () => {
	const { getNotificationRoute } = await loadNotificationRoute()

	assert.deepEqual(
		getNotificationRoute({
			reference_document_type: "Attendance",
			reference_document_name: "2026-12-17",
		}),
		{ name: "AttendanceDashboard" }
	)
})

test("non-attendance notifications retain their existing detail route", async () => {
	const { getNotificationRoute } = await loadNotificationRoute()

	assert.deepEqual(
		getNotificationRoute({
			reference_document_type: "Leave Application",
			reference_document_name: "LEAVE-001",
		}),
		{ name: "LeaveApplicationDetailView", params: { id: "LEAVE-001" } }
	)
})
