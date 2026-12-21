<?php
/**
 * UmbraEdit Docs — left navigation tree builder.
 *
 * Builds the documentation navigation tree (sections and pages) from the
 * `docs` custom post type hierarchy, mirroring the novelwriter.io sidebar.
 *
 * Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Return the top-level docs (no parent), ordered by menu_order then title.
 *
 * @return WP_Post[]
 */
function umbraedit_docs_root_pages() {
	return get_posts(
		array(
			'post_type'      => 'docs',
			'parent'         => 0,
			'posts_per_page' => -1,
			'orderby'        => 'menu_order title',
			'order'          => 'ASC',
		)
	);
}

/**
 * Return the child docs of a given parent id.
 *
 * @param int $parent_id Parent post id.
 * @return WP_Post[]
 */
function umbraedit_docs_children( $parent_id ) {
	return get_posts(
		array(
			'post_type'      => 'docs',
			'parent'         => $parent_id,
			'posts_per_page' => -1,
			'orderby'        => 'menu_order title',
			'order'          => 'ASC',
		)
	);
}

/**
 * Render one level of the navigation tree as nested <ul> markup.
 *
 * @param int $parent_id     Parent id (0 for top level).
 * @param int $current_id    The currently viewed doc id, to mark the active branch.
 * @param int $depth         Current recursion depth (for indentation/limits).
 * @return string HTML.
 */
function umbraedit_docs_render_nav( $parent_id = 0, $current_id = 0, $depth = 0 ) {
	$children = umbraedit_docs_children( $parent_id );
	if ( empty( $children ) ) {
		return '';
	}

	$out  = '<ul class="umbra-docs-nav-list umbra-docs-nav-depth-' . esc_attr( $depth ) . '">';
	foreach ( $children as $child ) {
		$grandchildren = umbraedit_docs_children( $child->ID );
		$is_active     = ( $child->ID === $current_id );
		$in_branch     = umbraedit_docs_is_ancestor( $current_id, $child->ID );
		$class         = 'umbra-docs-nav-item';
		if ( $is_active ) {
			$class .= ' is-active';
		}
		if ( $in_branch ) {
			$class .= ' is-in-branch';
		}
		if ( ! empty( $grandchildren ) ) {
			$class .= ' has-children';
		}

		$out .= '<li class="' . esc_attr( $class ) . '">';
		$out .= '<a href="' . esc_url( get_permalink( $child->ID ) ) . '" class="umbra-docs-nav-link">';
		$out .= esc_html( $child->post_title );
		$out .= '</a>';

		if ( ! empty( $grandchildren ) ) {
			$out .= umbraedit_docs_render_nav( $child->ID, $current_id, $depth + 1 );
		}
		$out .= '</li>';
	}
	$out .= '</ul>';
	return $out;
}

/**
 * Determine whether $ancestor_id is an ancestor of $descendant_id.
 *
 * @param int $descendant_id Candidate descendant.
 * @param int $ancestor_id   Candidate ancestor.
 * @return bool
 */
function umbraedit_docs_is_ancestor( $descendant_id, $ancestor_id ) {
	if ( ! $descendant_id || ! $ancestor_id || $descendant_id === $ancestor_id ) {
		return false;
	}
	$ancestor_ids = get_post_ancestors( $descendant_id );
	return in_array( $ancestor_id, $ancestor_ids, true );
}

/**
 * Build the breadcrumb trail for the current doc page.
 *
 * Returns an array of array( 'label' => string, 'url' => string|null ),
 * starting with the docs home and ending with the current page.
 *
 * @return array
 */
function umbraedit_docs_breadcrumbs() {
	$crumbs = array();

	// Docs home.
	$home_url = get_post_type_archive_link( 'docs' );
	if ( ! $home_url ) {
		$roots = umbraedit_docs_root_pages();
		$home_url = $roots ? get_permalink( $roots[0]->ID ) : home_url( '/' );
	}
	$crumbs[] = array(
		'label' => __( 'Docs', 'umbraedit-docs' ),
		'url'   => $home_url,
	);

	if ( is_singular( 'docs' ) ) {
		$post_id = get_the_ID();
		$ancestors = array_reverse( get_post_ancestors( $post_id ) );
		foreach ( $ancestors as $ancestor_id ) {
			$crumbs[] = array(
				'label' => get_the_title( $ancestor_id ),
				'url'   => get_permalink( $ancestor_id ),
			);
		}
		$crumbs[] = array(
			'label' => get_the_title( $post_id ),
			'url'   => null, // Current page — not a link.
		);
	}

	return $crumbs;
}