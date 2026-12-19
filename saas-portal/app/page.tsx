import Link from "next/link"

const products = [
	{ icon: "HR", title: "People operations", description: "Employee records, leave, shifts and HR workflows in one place." },
	{ icon: "AT", title: "Attendance and payroll", description: "Location-aware attendance and India payroll tools for everyday work." },
	{ icon: "ERP", title: "Business operations", description: "Connect people processes with ERPNext accounting, stock and operations." },
]

export default function HomePage() {
	return (
		<main>
			<section className="hero">
				<div className="container hero-grid">
					<div>
						<p className="eyebrow">A workspace for work and people</p>
						<h1>Make work simpler for your people and your business.</h1>
						<p className="lede">
							zHRMS brings HR, attendance, payroll and ERP operations together on a secure,
							independent company workspace.
						</p>
						<div className="hero-actions">
							<Link className="button" href="/start-trial">
								Start a 15-day trial
							</Link>
							<Link className="button secondary" href="/features/hrms">
								Explore HRMS
							</Link>
						</div>
						<p className="hero-note">Your trial starts after your workspace is provisioned.</p>
					</div>
					<div className="hero-card" aria-label="zHRMS product areas">
						<p className="hero-card-label">One company workspace</p>
						<div className="product-list">
							<div className="product-row"><span className="product-icon">HR</span>People and HR</div>
							<div className="product-row"><span className="product-icon">AT</span>Attendance and shifts</div>
							<div className="product-row"><span className="product-icon">PY</span>Payroll and benefits</div>
							<div className="product-row"><span className="product-icon">ERP</span>ERPNext operations</div>
						</div>
					</div>
				</div>
			</section>

			<section className="section">
				<div className="container">
					<div className="section-heading">
						<p className="eyebrow">Built around your day</p>
						<h2>Connected tools for the work your team already does.</h2>
						<p>
							Use dedicated HR and ERP workflows, with company data kept in its own Frappe
							workspace.
						</p>
					</div>
					<div className="feature-grid">
						{products.map((product) => (
							<article className="feature-card" key={product.title}>
								<span className="product-icon">{product.icon}</span>
								<h3>{product.title}</h3>
								<p>{product.description}</p>
							</article>
						))}
					</div>
				</div>
			</section>

			<section className="band">
				<div className="container">
					<p className="eyebrow">Start with your company</p>
					<h2>A workspace that belongs to your organization.</h2>
					<p>
						Choose a workspace name, verify your email and let the provisioning service prepare
						your isolated company site. No payment gateway is required to begin a trial.
					</p>
					<Link className="button secondary" href="/start-trial">
						Create a workspace
					</Link>
				</div>
			</section>
		</main>
	)
}
