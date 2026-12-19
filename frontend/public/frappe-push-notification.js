import { initializeApp } from "firebase/app"
import { getMessaging, getToken, deleteToken, isSupported, onMessage } from "firebase/messaging"

export default class FrappePushNotification {
	constructor(projectName) {
		this.storageKey = `firebase_token_${projectName}`
	}

	get owner() {
		return new URLSearchParams(document.cookie.split("; ").join("&")).get("user_id")
	}

	async initialize(registration) {
		this.serviceWorkerRegistration = registration
		if (!(await isSupported())) return
		this.messaging = getMessaging(initializeApp(window.frappe.boot.employee_push.config))
		onMessage(this.messaging, (payload) => this.handler?.(payload))
		if (this.isNotificationEnabled() && Notification.permission === "granted") {
			await this.enableNotification()
		}
	}

	onMessage(callback) {
		this.handler = callback
	}

	isNotificationEnabled() {
		const owner = localStorage.getItem(this.storageKey + "_owner")
		return Boolean(localStorage.getItem(this.storageKey)) && (!owner || owner === this.owner)
	}

	async request(method, args) {
		const response = await fetch("/api/method/hrms.api.employee_push." + method, {
			method: "POST",
			headers: { "Content-Type": "application/json", "X-Frappe-CSRF-Token": window.csrf_token },
			body: JSON.stringify(args),
		})
		if (!response.ok) throw new Error("Could not update device notification settings")
	}

	async enableNotification() {
		if (typeof Notification !== "undefined" && Notification.permission === "denied") {
			return { permission_granted: false, token: "" }
		}
		if (!this.messaging) throw new Error("Device messaging is unavailable. Reload and retry.")
		const permission = await Notification.requestPermission()
		if (permission !== "granted") return { permission_granted: false, token: "" }
		const previous = localStorage.getItem(this.storageKey)
		if (previous && !this.isNotificationEnabled()) await deleteToken(this.messaging)
		const token = await getToken(this.messaging, {
			vapidKey: window.frappe.boot.employee_push.vapid,
			serviceWorkerRegistration: this.serviceWorkerRegistration,
		})
		await this.request("register", { token, previous })
		localStorage.setItem(this.storageKey, token)
		localStorage.setItem(this.storageKey + "_owner", this.owner)
		return { permission_granted: true, token }
	}

	async disableNotification() {
		const token = localStorage.getItem(this.storageKey)
		if (token) await this.request("remove", { token })
		localStorage.removeItem(this.storageKey)
		localStorage.removeItem(this.storageKey + "_owner")
		if (this.messaging) await deleteToken(this.messaging)
	}
}
