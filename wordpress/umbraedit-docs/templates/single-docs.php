<?php
/**
 * UmbraEdit Docs — standalone single documentation page template.
 *
 * Renders a complete, self-contained HTML document with the novelwriter.io-style
 * layout: top navbar, left navigation tree, breadcrumbs, and content.
 *
 * This template deliberately does NOT call get_header()/get_footer(). It owns
 * the entire page so the documentation renders identically regardless of the
 * active theme (e.g. Frost). wp_head()/wp_footer() are still invoked so core
 * WordPress hooks (SEO, analytics, scripts) keep working, but no visible theme
 * chrome is included — the layout below is the whole page.
 *
 * Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Ensure the post is set up (the main query is already singular for this template).
while ( have_posts() ) {
	the_post();
	$current_id = get_the_ID();
	$doc_title  = get_the_title();
	break;
}

$crumbs   = umbraedit_docs_breadcrumbs();
$nav_html = umbraedit_docs_render_nav( 0, $current_id );

$docs_home_url = get_post_type_archive_link( 'docs' );
if ( ! $docs_home_url ) {
	$roots = umbraedit_docs_root_pages();
	$docs_home_url = $roots ? get_permalink( $roots[0]->ID ) : home_url( '/' );
}

$github_url = defined( 'UMBRAEDIT_DOCS_GITHUB_URL' ) ? UMBRAEDIT_DOCS_GITHUB_URL : 'https://github.com/bdmurphy73/UmbraEdit';
?>
<!DOCTYPE html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<title><?php echo esc_html( $doc_title ); ?> &lsaquo; <?php echo esc_html( get_bloginfo( 'name' ) ); ?></title>
	<?php wp_head(); ?>
</head>

<body <?php body_class( 'umbraedit-docs-standalone' ); ?>>
<?php wp_body_open(); ?>

<div class="umbra-docs-layout">

	<!-- ===== Top navbar ===== -->
	<nav class="umbra-docs-navbar" aria-label="<?php esc_attr_e( 'Documentation navigation', 'umbraedit-docs' ); ?>">
		<div class="umbra-docs-navbar-inner">
			<a class="umbra-docs-brand" href="<?php echo esc_url( $docs_home_url ); ?>">
				<span class="umbra-docs-brand-text">UmbraEdit <span class="umbra-docs-brand-sub">Docs</span></span>
			</a>

			<div class="umbra-docs-navbar-spacer"></div>

			<div class="umbra-docs-navbar-actions">
				<?php
				/**
				 * Fires in the navbar actions area (search, language dropdown,
				 * external links). Plugins/child themes can hook here. The
				 * language dropdown is added once the translation pipeline lands.
				 */
				do_action( 'umbra_docs_navbar_actions' );
				?>
				<a class="umbra-docs-navlink" href="<?php echo esc_url( $github_url ); ?>" target="_blank" rel="noopener">
					<?php esc_html_e( 'GitHub', 'umbraedit-docs' ); ?>
				</a>
			</div>
		</div>
	</nav>

	<div class="umbra-docs-body">

		<!-- ===== Left navigation tree ===== -->
		<aside class="umbra-docs-sidebar" aria-label="<?php esc_attr_e( 'Documentation sections', 'umbraedit-docs' ); ?>">
			<div class="umbra-docs-sidebar-inner">
				<?php echo $nav_html; // phpcs:ignore WordPress.Security.EscapeOutput -- built with esc_* in nav-tree.php ?>
			</div>
		</aside>

		<!-- ===== Main content ===== -->
		<main class="umbra-docs-main" id="main-content">

			<!-- Breadcrumbs -->
			<nav class="umbra-docs-breadcrumbs" aria-label="<?php esc_attr_e( 'Breadcrumb', 'umbraedit-docs' ); ?>">
				<ol>
					<?php foreach ( $crumbs as $i => $crumb ) : ?>
						<?php
						$is_last = ( $i === count( $crumbs ) - 1 );
						?>
						<li>
							<?php if ( ! $is_last && ! empty( $crumb['url'] ) ) : ?>
								<a href="<?php echo esc_url( $crumb['url'] ); ?>"><?php echo esc_html( $crumb['label'] ); ?></a>
								<span class="umbra-docs-crumb-sep" aria-hidden="true">&rsaquo;</span>
							<?php else : ?>
								<span class="umbra-docs-crumb-current" aria-current="page"><?php echo esc_html( $crumb['label'] ); ?></span>
							<?php endif; ?>
						</li>
					<?php endforeach; ?>
				</ol>
			</nav>

			<!-- Article -->
			<article class="umbra-docs-article">
				<header class="umbra-docs-article-header">
					<h1 class="umbra-docs-title"><?php echo esc_html( $doc_title ); ?></h1>
				</header>

				<div class="umbra-docs-content">
					<?php
					rewind_posts();
					while ( have_posts() ) {
						the_post();
						the_content();
					}
					?>
				</div>
			</article>

			<!-- Prev / next navigation -->
			<nav class="umbra-docs-prevnext" aria-label="<?php esc_attr_e( 'Previous and next', 'umbraedit-docs' ); ?>">
				<?php
				$prev_link = get_previous_post_link( '%link', '&laquo; %title', true, '', $current_id );
				$next_link = get_next_post_link( '%link', '%title &raquo;', true, '', $current_id );
				if ( $prev_link ) {
					echo '<span class="umbra-docs-prev">' . wp_kses_post( $prev_link ) . '</span>';
				}
				if ( $next_link ) {
					echo '<span class="umbra-docs-next">' . wp_kses_post( $next_link ) . '</span>';
				}
				?>
			</nav>

		</main>
	</div>
</div>

<?php wp_footer(); ?>
</body>
</html>