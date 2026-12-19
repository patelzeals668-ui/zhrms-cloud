import { VerifyForm } from "./VerifyForm"

export default async function VerifyEmailPage({
	searchParams,
}: {
	searchParams: Promise<{ email?: string; token?: string }>
}) {
	const { email = "", token = "" } = await searchParams
	if (!email || !token) {
		return (
			<main className="container form-layout">
				<section className="form-card">
					<h1>Verification link unavailable</h1>
					<p className="form-intro">The link is incomplete. Request a new verification email to continue.</p>
				</section>
			</main>
		)
	}
	return <VerifyForm email={email} token={token} />
}
