import assert from "node:assert/strict"
import test from "node:test"

test("a denied notification permission is not requested again", async () => {
	const previousNotification = globalThis.Notification
	let requestCount = 0
	globalThis.Notification = {
		permission: "denied",
		requestPermission() {
			requestCount += 1
			return Promise.resolve("denied")
		},
	}

	try {
		const { default: FrappePushNotification } = await import(
			"../public/frappe-push-notification.js"
		)
		const push = new FrappePushNotification("hrms")
		let result = null
		try {
			result = await push.enableNotification()
		} catch {
			result = null
		}

		assert.deepEqual(result, { permission_granted: false, token: "" })
		assert.equal(requestCount, 0)
	} finally {
		if (previousNotification === undefined) {
			delete globalThis.Notification
		} else {
			globalThis.Notification = previousNotification
		}
	}
})
