import Link from "next/link"
import { PageIntro } from "@/app/components/SiteContent"

const modules = [
	["Finance", "Use ERPNext accounting and company financial workflows alongside HR operations."],
	["Stock and purchasing", "Connect purchasing and inventory operations to the same company workspace."],
	["Sales and operations", "Use ERPNext modules for sales, buying and operational records."],
	["India localization", "Use the installed India payroll and localization apps where configured for your company."],
]

export default function ErpPage() {
	return (
		<main>
			<PageIntro
				kicker="Enterprise resource planning"
				title="Bring business operations into the same system."
				description="ERPNext provides the business records and workflows that complement your HR and payroll operations."
			/>
			<section className="content-section">
				<div className="container two-column">
					{modules.map(([title, description]) => (
						<article className="content-card" key={title}>
							<h3>{title}</h3>
							<p>{description}</p>
						</article>
					))}
				</div>
				<div className="container" style={{ marginTop: "2rem" }}>
					<Link className="button" href="/contact">Discuss your requirements</Link>
				</div>
			</section>
		</main>
	)
}
