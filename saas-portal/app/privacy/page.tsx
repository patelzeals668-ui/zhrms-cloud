import { PageIntro } from "@/app/components/SiteContent"

export default function PrivacyPage() {
	return (
		<main>
			<PageIntro
				kicker="Privacy"
				title="How zHRMS handles account and workspace information."
				description="This service notice describes the information used to create and operate a zHRMS workspace. It must be reviewed against the final hosting, email and Firebase configuration before public launch."
			/>
			<section className="content-section">
				<div className="container">
					<article className="content-card">
						<h3>Information provided by customers</h3>
						<p>
							Account registration uses a name, work email address, company name and requested
							workspace name. Email verification and account security events are recorded to
							protect access and operate provisioning.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Workspace information</h3>
						<p>
							Customer administrators and their users may store employee, attendance, leave,
							payroll and ERP records in a customer workspace. Customers control the content
							and are responsible for providing appropriate notices and permissions to their
							employees.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Location and notifications</h3>
						<p>
							When an organization enables location-based attendance, the application may
							process check-in coordinates and reported GPS accuracy for the attendance record.
							Supported push notifications use the existing Firebase delivery integration.
							Exact retention and processor terms depend on the deployed configuration.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Use, retention and requests</h3>
						<p>
							Information is used to authenticate users, provision isolated workspaces, operate
							the selected HR and ERP features, provide support and maintain service security.
							Workspace data is not automatically deleted when a trial expires. Retention,
							export, deletion and data-subject request procedures must be finalized in the
							customer agreement before launch.
						</p>
						<h3 style={{ marginTop: "1.5rem" }}>Questions</h3>
						<p>
							Use the <a className="text-link" href="/contact">contact form</a> for privacy
							questions. A monitored support address must be configured for messages to be
							delivered.
						</p>
					</article>
				</div>
			</section>
		</main>
	)
}
