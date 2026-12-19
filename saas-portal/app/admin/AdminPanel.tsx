"use client"

import { useEffect, useState } from "react"
import { portalRequest } from "@/app/lib/api"

type Customer = {
	name: string
	email: string
	company_name: string
	workspace_slug: string
	status: string
}

type Tenant = {
	name: string
	domain: string
	provisioning_status: string
	subscription_status: string
	trial_expires_on: string | null
	employee_count: number
	health_status: string
}

type Job = {
	name: string
	tenant: string
	status: string
	attempts: number
	last_error: string
}

type AuditEvent = {
	name: string
	actor: string
	action: string
	target: string
	creation: string
}

type Overview = {
	customers: Customer[]
	tenants: Tenant[]
	jobs: Job[]
	audit_events: AuditEvent[]
}

export function AdminPanel() {
	const [overview, setOverview] = useState<Overview | null>(null)
	const [error, setError] = useState("")
	const [notice, setNotice] = useState("")

	async function load() {
		setError("")
		try {
			const response = await portalRequest<{ message: Overview }>("admin")
			setOverview(response.message)
		} catch (reason) {
			setError(reason instanceof Error ? reason.message : "The control-plane data could not be loaded.")
		}
	}

	async function updateSubscription(tenant: Tenant, status: string) {
		setError("")
		setNotice("")
		try {
			await portalRequest("subscription", "POST", { tenant: tenant.name, status })
			setNotice(`${tenant.domain} subscription set to ${status}.`)
			await load()
		} catch (reason) {
			setError(reason instanceof Error ? reason.message : "Subscription update failed.")
		}
	}

	async function retry(tenant: Tenant) {
		setError("")
		setNotice("")
		try {
			await portalRequest("retry", "POST", { tenant: tenant.name })
			setNotice(`Provisioning retry queued for ${tenant.domain}.`)
			await load()
		} catch (reason) {
			setError(reason instanceof Error ? reason.message : "Provisioning retry failed.")
		}
	}

	useEffect(() => {
		let active = true
		portalRequest<{ message: Overview }>("admin").then(
			(response) => {
				if (active) setOverview(response.message)
			},
			(reason: unknown) => {
				if (active) {
					setError(reason instanceof Error ? reason.message : "The control-plane data could not be loaded.")
				}
			},
		)
		return () => {
			active = false
		}
	}, [])

	return (
		<main className="container admin-section">
			<div>
				<p className="eyebrow">Control plane</p>
				<h1>Super Admin</h1>
				<p className="lede">Live customer, tenant, job and audit records from the control site.</p>
			</div>
			{error && <p className="form-status error" role="alert">{error}</p>}
			{notice && <p className="form-status" role="status">{notice}</p>}
			{overview && (
				<>
					<section>
						<h2>Tenants</h2>
						<div className="table-wrap">
							<table>
								<thead>
									<tr>
										<th>Domain</th><th>Provisioning</th><th>Subscription</th>
										<th>Trial ends</th><th>Employees</th><th>Health</th><th>Actions</th>
									</tr>
								</thead>
								<tbody>
									{overview.tenants.map((tenant) => (
										<tr key={tenant.name}>
											<td>{tenant.domain}</td>
											<td>{tenant.provisioning_status}</td>
											<td>{tenant.subscription_status}</td>
											<td>{tenant.trial_expires_on ?? "—"}</td>
											<td>{tenant.employee_count}</td>
											<td>{tenant.health_status}</td>
											<td>
												<div className="admin-actions">
													<button onClick={() => updateSubscription(tenant, "Active")}>Activate</button>
													<button onClick={() => updateSubscription(tenant, "Suspended")}>Suspend</button>
													<button onClick={() => updateSubscription(tenant, "Trial")}>Trial</button>
													{tenant.provisioning_status === "Failed" && (
														<button onClick={() => retry(tenant)}>Retry</button>
													)}
												</div>
											</td>
										</tr>
									))}
								</tbody>
							</table>
						</div>
					</section>
					<section>
						<h2>Customers</h2>
						<div className="table-wrap">
							<table>
								<thead><tr><th>Company</th><th>Workspace</th><th>Email</th><th>Status</th></tr></thead>
								<tbody>
									{overview.customers.map((customer) => (
										<tr key={customer.name}>
											<td>{customer.company_name}</td><td>{customer.workspace_slug}</td>
											<td>{customer.email}</td><td>{customer.status}</td>
										</tr>
									))}
								</tbody>
							</table>
						</div>
					</section>
					<section>
						<h2>Provisioning jobs</h2>
						<div className="table-wrap">
							<table>
								<thead><tr><th>Job</th><th>Tenant</th><th>Status</th><th>Attempts</th><th>Last error</th></tr></thead>
								<tbody>
									{overview.jobs.map((job) => (
										<tr key={job.name}>
											<td>{job.name}</td><td>{job.tenant}</td><td>{job.status}</td>
											<td>{job.attempts}</td><td>{job.last_error}</td>
										</tr>
									))}
								</tbody>
							</table>
						</div>
					</section>
					<section>
						<h2>Audit events</h2>
						<div className="table-wrap">
							<table>
								<thead><tr><th>Time</th><th>Actor</th><th>Action</th><th>Target</th></tr></thead>
								<tbody>
									{overview.audit_events.map((event) => (
										<tr key={event.name}>
											<td>{event.creation}</td><td>{event.actor}</td>
											<td>{event.action}</td><td>{event.target}</td>
										</tr>
									))}
								</tbody>
							</table>
						</div>
					</section>
				</>
			)}
		</main>
	)
}
