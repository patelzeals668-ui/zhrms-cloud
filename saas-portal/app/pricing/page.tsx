import Link from "next/link"
import { PageIntro } from "@/app/components/SiteContent"

export default function PricingPage() {
	return (
		<main>
			<PageIntro
				kicker="Trial and subscriptions"
				title="Try zHRMS in your own company workspace."
				description="A default 15-day trial begins only after tenant provisioning and health checks succeed. Subscription pricing is discussed with your organization."
			/>
			<section className="content-section">
				<div className="container two-column">
					<article className="content-card">
						<p className="eyebrow">Trial</p>
						<h2>15 days</h2>
						<p>
							Provisioning and email verification happen first. The trial clock begins after the
							workspace has been successfully activated.
						</p>
						<ul className="check-list">
							<li>Independent company site and database</li>
							<li>HRMS, ERPNext, India Payroll and Smart Attendance apps</li>
							<li>Trial duration can be adjusted by an authorized administrator</li>
						</ul>
						<Link className="button" href="/start-trial" style={{ marginTop: "1.5rem" }}>
							Start free trial
						</Link>
					</article>
					<article className="content-card">
						<p className="eyebrow">Subscription</p>
						<h3>Talk with our team</h3>
						<p>
							Subscription amounts and payment methods are not published until a commercial
							plan is configured. No payment details are requested during registration.
						</p>
						<Link className="button secondary" href="/contact" style={{ marginTop: "1.5rem" }}>
							Contact about pricing
						</Link>
					</article>
				</div>
			</section>
		</main>
	)
}
