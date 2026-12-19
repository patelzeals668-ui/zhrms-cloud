import Link from "next/link"
import { PageIntro } from "@/app/components/SiteContent"

export default function AttendancePayrollPage() {
	return (
		<main>
			<PageIntro
				kicker="Attendance and payroll"
				title="Support the workday from check-in through payroll."
				description="Smart Attendance and India Payroll are part of the existing zHRMS application stack, with company policies controlling how they are used."
			/>
			<section className="content-section">
				<div className="container two-column">
					<article className="content-card">
						<h3>Smart attendance</h3>
						<p>
							Employees can record attendance using the existing mobile-friendly workflow.
							Location accuracy and configured shift locations are validated by the server.
						</p>
					</article>
					<article className="content-card">
						<h3>Payroll and attendance records</h3>
						<p>
							Use HRMS attendance records with India payroll processes. Availability depends on
							your workspace configuration and company policies.
						</p>
					</article>
					<article className="content-card">
						<h3>Shifts and approvals</h3>
						<p>
							Coordinate shift assignments, shift requests and approval responsibilities with
							the employee&apos;s reporting setup.
						</p>
					</article>
					<article className="content-card">
						<h3>Notifications</h3>
						<p>
							The existing Firebase notification delivery is retained for supported employee
							reminders and push notifications.
						</p>
					</article>
				</div>
				<div className="container" style={{ marginTop: "2rem" }}>
					<Link className="button" href="/start-trial">Start a free trial</Link>
				</div>
			</section>
		</main>
	)
}
