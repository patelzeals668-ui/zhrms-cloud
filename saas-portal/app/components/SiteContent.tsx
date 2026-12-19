export function PageIntro({
	kicker,
	title,
	description,
}: {
	kicker: string
	title: string
	description: string
}) {
	return (
		<section className="page-hero">
			<div className="container">
				<p className="eyebrow">{kicker}</p>
				<h1>{title}</h1>
				<p className="lede">{description}</p>
			</div>
		</section>
	)
}
