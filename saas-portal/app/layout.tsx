import type { Metadata } from "next"
import Link from "next/link"
import type { ReactNode } from "react"
import "./globals.css"

export const metadata: Metadata = {
	title: {
		default: "zHRMS | People, attendance and business operations",
		template: "%s | zHRMS",
	},
	description:
		"Bring HR, attendance, payroll and ERP operations together with a Frappe-powered workspace.",
}

function Brand() {
	return (
		<Link className="brand" href="/" aria-label="zHRMS home">
			<span className="brand-mark" aria-hidden="true">
				z
			</span>
			<span>zHRMS</span>
		</Link>
	)
}

export function SiteHeader() {
	return (
		<header className="site-header">
			<div className="container header-inner">
				<Brand />
				<nav className="nav-links" aria-label="Main navigation">
					<Link href="/features/hrms">HRMS</Link>
					<Link href="/features/erp">ERP</Link>
					<Link href="/attendance-payroll">Attendance &amp; payroll</Link>
					<Link href="/pricing">Pricing</Link>
					<Link href="/contact">Contact</Link>
				</nav>
				<div className="header-actions">
					<Link href="/signin">Sign in</Link>
					<Link className="button" href="/start-trial">
						Start free trial
					</Link>
				</div>
			</div>
		</header>
	)
}

export function SiteFooter() {
	return (
		<footer className="site-footer">
			<div className="container footer-inner">
				<div className="footer-brand">
					<Brand />
					<p>HR, attendance, payroll and ERP operations in one company workspace.</p>
					<small>© {new Date().getFullYear()} zHRMS</small>
				</div>
				<nav className="footer-links" aria-label="Legal and product links">
					<Link href="/features/hrms">HRMS</Link>
					<Link href="/features/erp">ERP</Link>
					<Link href="/pricing">Trial &amp; pricing</Link>
					<Link href="/contact">Contact</Link>
					<Link href="/privacy">Privacy</Link>
					<Link href="/terms">Terms</Link>
				</nav>
			</div>
		</footer>
	)
}

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
	return (
		<html lang="en">
			<body>
				<SiteHeader />
				{children}
				<SiteFooter />
			</body>
		</html>
	)
}
