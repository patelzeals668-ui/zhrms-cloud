<template>
	<div class="flex flex-col bg-white rounded w-full py-6 px-4 border-none">
		<h2 class="text-lg font-bold text-gray-900">
			{{ __("Hey, {0} 👋", [employee?.data?.first_name]) }}
		</h2>

		<template v-if="settings.data?.allow_employee_checkin_from_mobile_app">
			<div class="font-medium text-sm text-gray-500 mt-1.5" v-if="lastLog?.time">
				<span>{{
					__("Last {0} was at {1}", [__(lastLogType), formatTimestamp(lastLog.time)])
				}}</span>
				<span class="whitespace-pre"> &middot; </span>
				<router-link :to="{ name: 'EmployeeCheckinListView' }" v-slot="{ navigate }">
					<span @click="navigate" class="underline">{{ __("View List") }}</span>
				</router-link>
			</div>
			<Button
				class="mt-4 mb-1 drop-shadow-sm py-5 text-base"
				id="open-checkin-modal"
				:loading="checkins.loading"
				:disabled="punchSettings.loading"
				@click="handleEmployeeCheckin"
			>
				<template #prefix>
					<FeatherIcon
						:name="nextAction.action === 'IN' ? 'arrow-right-circle' : 'arrow-left-circle'"
						class="w-4"
					/>
				</template>
				{{ nextAction.label }}
			</Button>
		</template>

		<div v-else class="font-medium text-sm text-gray-500 mt-1.5">
			{{ dayjs().format("ddd, D MMMM, YYYY") }}
		</div>
	</div>

	<ion-modal
		v-if="settings.data?.allow_employee_checkin_from_mobile_app"
		ref="modal"
		trigger="open-checkin-modal"
		:initial-breakpoint="1"
		:breakpoints="[0, 1]"
		@didDismiss="closePunchModal"
	>
		<div class="h-120 w-full flex flex-col items-center justify-center gap-5 p-4 mb-5">
			<div class="flex flex-col gap-1.5 mt-2 items-center justify-center">
				<div class="font-bold text-xl">
					{{ dayjs(checkinTimestamp).format("hh:mm:ss a") }}
				</div>
				<div class="font-medium text-gray-500 text-sm">
					{{ dayjs().format("D MMM, YYYY") }}
				</div>
			</div>

			<template v-if="settings.data?.allow_geolocation_tracking">
				<span v-if="locationStatus" class="font-medium text-gray-500 text-sm">
					{{ locationStatus }}
				</span>
				<Button
					v-if="
						locationError ||
						(!locationReady && !locationLoading) ||
						accuracyExceedsLimit
					"
					variant="subtle"
					:disabled="locationLoading"
					@click="fetchLocation"
				>
					{{ locationLoading ? __("Retrying location...") : __("Retry Location") }}
				</Button>

				<div
					v-if="locationReady"
					class="rounded border-4 translate-z-0 block overflow-hidden w-full h-170"
				>
					<iframe
						width="100%"
						height="170"
						frameborder="0"
						scrolling="no"
						marginheight="0"
						marginwidth="0"
						style="border: 0"
						:src="`https://maps.google.com/maps?q=${latitude},${longitude}&hl=en&z=15&amp;output=embed`"
					>
					</iframe>
				</div>
				<span v-if="gpsAccuracy !== null" class="font-medium text-gray-500 text-sm">
					{{ __("GPS accuracy: {0} m", [gpsAccuracy.toFixed(1)]) }}
				</span>
			</template>
			<p v-else class="text-center text-sm text-gray-500">
				{{ __("GPS attendance is not enabled. Contact HR before checking in.") }}
			</p>

			<template v-if="punchSettings.data?.capture_photo">
				<p class="text-center text-xs text-gray-500">
					{{ __("Location and a camera photo are used only for this check-in or check-out.") }}
				</p>
				<video
					ref="cameraPreview"
					v-show="!photoData"
					class="w-full max-h-48 rounded object-cover"
					autoplay
					playsinline
					muted
				></video>
				<img
					v-if="photoData"
					:src="photoData"
					class="w-full max-h-48 rounded object-cover"
					alt="Punch photo preview"
				/>
				<span v-if="cameraStatus" class="font-medium text-gray-500 text-sm">{{
					cameraStatus
				}}</span>
				<Button
					variant="subtle"
					class="w-full py-3 text-sm"
					:disabled="!cameraReady"
					@click="capturePhoto"
				>
					{{ photoData ? __("Retake photo") : __("Capture photo") }}
				</Button>
				<Button
					v-if="cameraStatus && !cameraReady"
					variant="subtle"
					class="w-full py-3 text-sm"
					@click="retryCamera"
				>
					{{ __("Retry Camera") }}
				</Button>
			</template>

			<p v-if="punchBlockReason" role="status" class="w-full text-center text-sm text-red-700">
				{{ punchBlockReason }}
			</p>
			<p v-if="submitError" role="alert" class="w-full text-center text-sm text-red-700">
				{{ submitError }}
			</p>
			<Button
				:loading="punch.loading"
				variant="solid"
				class="w-full py-5 text-sm disabled:bg-gray-700"
				:disabled="!canSubmitPunch"
				@click="submitLog(nextAction.action)"
			>
				{{ __("Confirm {0}", [nextAction.label]) }}
			</Button>
		</div>
	</ion-modal>
</template>

<script setup>
import { createResource, toast, FeatherIcon } from "frappe-ui"
import { computed, inject, ref, onMounted, onBeforeUnmount, nextTick } from "vue"
import { IonModal, modalController } from "@ionic/vue"

import { formatTimestamp } from "@/utils/formatters"
import { settings } from "@/data/settings"

const DOCTYPE = "Employee Checkin"

const socket = inject("$socket")
const employee = inject("$employee")
const dayjs = inject("$dayjs")
const __ = inject("$translate")
const checkinTimestamp = ref(null)
const latitude = ref(null)
const longitude = ref(null)
const gpsAccuracy = ref(null)
const gpsCapturedAt = ref(null)
const locationStatus = ref("")
const locationError = ref("")
const locationLoading = ref(false)
const cameraStatus = ref("")
const cameraPreview = ref(null)
const cameraStream = ref(null)
const cameraReady = ref(false)
const photoData = ref(null)
const submitError = ref("")

const punchSettings = createResource({
	url: "smart_attendance.api.get_punch_settings",
	auto: true,
})

const punch = createResource({
	url: "smart_attendance.api.record_punch",
})

const checkins = createResource({
	url: "smart_attendance.api.get_my_checkins",
	params: { page_length: 20 },
	auto: true,
})

const lastLog = computed(() => {
	if (!checkins.data?.length) return null
	return checkins.data[0]
})

const lastLogType = computed(() => {
	return lastLog?.value?.log_type === "IN" ? "check-in" : "check-out"
})

const nextAction = computed(() => {
	return lastLog?.value?.log_type === "IN"
		? { action: "OUT", label: __("Check Out") }
		: { action: "IN", label: __("Check In") }
})

const locationReady = computed(() => {
	return latitude.value !== null && longitude.value !== null && gpsAccuracy.value !== null
})

const accuracyExceedsLimit = computed(() => {
	const maxAccuracy = Number(punchSettings.data?.max_accuracy_m)
	return (
		gpsAccuracy.value !== null &&
		Number.isFinite(maxAccuracy) &&
		maxAccuracy > 0 &&
		gpsAccuracy.value > maxAccuracy
	)
})

const punchBlockReason = computed(() => {
	if (punchSettings.loading) return __("Loading attendance requirements...")
	if (punchSettings.error) return getErrorMessage(punchSettings.error, __("Could not load attendance requirements."))
	if (!punchSettings.data) return __("Attendance requirements are unavailable. Reload the page.")
	if (!settings.data) {
		if (settings.loading) return __("Loading HR settings...")
		return getErrorMessage(settings.error, __("HR settings are unavailable."))
	}
	if (!punchSettings.data.require_geolocation || !settings.data.allow_geolocation_tracking) {
		return __("GPS attendance is not enabled. Contact HR.")
	}
	if (locationLoading.value) return __("Waiting for GPS location...")
	if (locationError.value) return locationError.value
	if (!locationReady.value) return __("GPS coordinates and accuracy are required.")

	const maxAccuracy = Number(punchSettings.data.max_accuracy_m)
	if (!Number.isFinite(maxAccuracy) || maxAccuracy <= 0) {
		return __("The GPS accuracy requirement is not configured correctly. Contact HR.")
	}
	if (!Number.isFinite(gpsAccuracy.value) || gpsAccuracy.value <= 0) {
		return __("The browser did not provide a valid GPS accuracy measurement.")
	}
	if (gpsAccuracy.value > maxAccuracy) {
		return __(
			"GPS accuracy is {0} m; the requirement is {1} m or better. Retry Location or move to an area with a clearer GPS signal.",
			[gpsAccuracy.value.toFixed(1), maxAccuracy.toFixed(1)]
		)
	}
	if (punchSettings.data.require_photo && !photoData.value) {
		return cameraStatus.value || __("Capture a camera photo before confirming the punch.")
	}
	return ""
})

const canSubmitPunch = computed(() => !punch.loading && !punchBlockReason.value)

function getErrorMessage(error, fallback) {
	const messages = Array.isArray(error?.messages) ? error.messages.filter(Boolean) : []
	return messages.join("\n") || error?.message || fallback
}

function handleLocationSuccess(position) {
	latitude.value = position.coords.latitude
	longitude.value = position.coords.longitude
	gpsAccuracy.value = position.coords.accuracy
	gpsCapturedAt.value = new Date(position.timestamp).toISOString()

	locationStatus.value = [
		__("Latitude: {0}°", [Number(latitude.value).toFixed(5)]),
		__("Longitude: {0}°", [Number(longitude.value).toFixed(5)]),
		__("Accuracy: {0} m", [Number(gpsAccuracy.value).toFixed(1)]),
	].join(", ")
}

function handleLocationError(error) {
	const prefix = __("Unable to retrieve your location")
	locationError.value = error
		? `${prefix}: ERROR(${error.code ?? "unknown"}): ${error.message || __("Unknown location error")}`
		: prefix
	locationStatus.value = locationError.value
}

let cancelSampling
const fetchLocation = () => {
	cancelSampling?.()
	locationLoading.value = true
	locationError.value = ""
	latitude.value = longitude.value = gpsAccuracy.value = gpsCapturedAt.value = null
	locationStatus.value = __("Locating...")

	return new Promise((resolve) => {
		let best = null
		let lastError
		let samples = 0
		let watch
		const finish = () => {
			clearTimeout(timer)
			if (watch !== undefined) navigator.geolocation.clearWatch(watch)
			cancelSampling = null
			if (!best) handleLocationError(lastError)
			locationLoading.value = false
			resolve(best)
		}
		const timer = setTimeout(finish, 20000)
		cancelSampling = finish
		if (!navigator.geolocation) return finish()
		watch = navigator.geolocation.watchPosition((position) => {
			samples++
			const { latitude, longitude, accuracy } = position.coords
			const age = Date.now() - position.timestamp
			if (age >= -5000 && age <= 15000 && Number.isFinite(latitude) && Math.abs(latitude) <= 90 &&
				Number.isFinite(longitude) && Math.abs(longitude) <= 180 && Number.isFinite(accuracy) &&
				accuracy > 0 && (!best || accuracy < best.coords.accuracy)) {
				best = position
				handleLocationSuccess(best)
			}
			if (best?.coords.accuracy <= punchSettings.data?.max_accuracy_m || samples >= 12) finish()
		}, (error) => {
			lastError = error
			if (error.code === 1) finish()
		}, { enableHighAccuracy: true, maximumAge: 0, timeout: 18000 })
	})
}

const startCamera = async () => {
	if (!navigator.mediaDevices?.getUserMedia) {
		throw new Error(__("Camera capture is not supported by this browser"))
	}

	cameraStatus.value = __("Requesting camera permission...")
	cameraStream.value = await navigator.mediaDevices.getUserMedia({
		audio: false,
		video: { facingMode: "user", width: { ideal: 1280 }, height: { ideal: 720 } },
	})
	await nextTick()
	if (cameraPreview.value) {
		cameraPreview.value.srcObject = cameraStream.value
		await cameraPreview.value.play()
		cameraReady.value = true
		cameraStatus.value = ""
	}
}

const retryCamera = async () => {
	cameraStatus.value = ""
	try {
		await startCamera()
	} catch (error) {
		cameraReady.value = false
		cameraStatus.value = error.message || __("Unable to open the camera")
	}
}

let requestId
const handleEmployeeCheckin = async () => {
	requestId = createRequestId()
	checkinTimestamp.value = dayjs().format("YYYY-MM-DD HH:mm:ss")
	latitude.value = null
	longitude.value = null
	gpsAccuracy.value = null
	gpsCapturedAt.value = null
	photoData.value = null
	submitError.value = ""
	locationStatus.value = ""
	locationError.value = ""
	cameraStatus.value = ""

	const tasks = []
	if (punchSettings.data?.require_geolocation) tasks.push(fetchLocation())
	if (punchSettings.data?.capture_photo) {
		tasks.push(retryCamera())
	}
	await Promise.allSettled(tasks)
}

const capturePhoto = () => {
	const video = cameraPreview.value
	if (!video?.videoWidth || !video?.videoHeight) {
		cameraStatus.value = __("Camera is not ready yet")
		return
	}
	const canvas = document.createElement("canvas")
	const scale = Math.min(1, 1280 / video.videoWidth)
	canvas.width = Math.round(video.videoWidth * scale)
	canvas.height = Math.round(video.videoHeight * scale)
	const context = canvas.getContext("2d")
	if (!context) {
		cameraStatus.value = __("Could not prepare the camera photo.")
		return
	}
	context.drawImage(video, 0, 0, canvas.width, canvas.height)
	const imageData = canvas.toDataURL("image/jpeg", 0.82)
	if (!imageData.startsWith("data:image/jpeg;base64,")) {
		cameraStatus.value = __("Could not capture a valid JPEG photo.")
		return
	}
	photoData.value = imageData
	cameraStatus.value = ""
}

const stopCamera = () => {
	cameraStream.value?.getTracks().forEach((track) => track.stop())
	cameraStream.value = null
	cameraReady.value = false
	if (cameraPreview.value) cameraPreview.value.srcObject = null
}

const closePunchModal = () => {
	cancelSampling?.()
	stopCamera()
}

const createRequestId = () => {
	if (crypto.randomUUID) return crypto.randomUUID()
	const values = new Uint8Array(16)
	crypto.getRandomValues(values)
	return Array.from(values, (value) => value.toString(16).padStart(2, "0")).join("")
}

const submitLog = async (logType) => {
	if (punch.loading || locationLoading.value) return
	if (Date.now() - Date.parse(gpsCapturedAt.value) > 45000) await fetchLocation()
	if (!canSubmitPunch.value) return
	const actionLabel = logType === "IN" ? __("Check-in") : __("Check-out")
	submitError.value = ""

	punch.submit(
		{
			log_type: logType,
			latitude: latitude.value,
			longitude: longitude.value,
			gps_accuracy_m: gpsAccuracy.value,
			gps_captured_at: gpsCapturedAt.value,
			client_request_id: requestId,
			photo_data: photoData.value,
		},
		{
			onSuccess(data) {
				if (!data?.name) {
					toast({
						title: __("Error"),
						text: __("{0} failed!", [actionLabel]),
						icon: "alert-circle",
						position: "bottom-center",
						iconClasses: "text-red-500",
					})
					return
				}

				checkins.reload()
				stopCamera()
				modalController.dismiss()
				toast({
					title: __("Success"),
					text: __("{0} successful!", [actionLabel]),
					icon: "check-circle",
					position: "bottom-center",
					iconClasses: "text-green-500",
				})
			},
			onError(error) {
				submitError.value = getErrorMessage(error, __("{0} failed!", [actionLabel]))

				toast({
					title: __("Error"),
					text: submitError.value,
					icon: "alert-circle",
					position: "bottom-center",
					iconClasses: "text-red-500",
				})
			},
		}
	)
}

onMounted(() => {
	socket.emit("doctype_subscribe", DOCTYPE)
	socket.on("list_update", (data) => {
		if (data.doctype == DOCTYPE) {
			checkins.reload()
		}
	})
})

onBeforeUnmount(() => {
	cancelSampling?.()
	stopCamera()
	socket.emit("doctype_unsubscribe", DOCTYPE)
	socket.off("list_update")
})
</script>
