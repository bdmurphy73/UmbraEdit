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
 * Uses the cached children map so this shares the single nav-tree query.
 *
 * @return WP_Post[]
 */
function umbraedit_docs_root_pages() {
	$children_map = umbraedit_docs_get_children_map();
	return $children_map[0] ?? array();
}

/**
 * Return the documentation home post id (first top-level docs page).
 *
 * The docs home is the "User Guide" overview post (ordered by menu_order).
 * It is the target of the navbar brand and the "Docs" breadcrumb, so it is
 * deliberately omitted from the sidebar tree. Returns 0 when no docs exist.
 *
 * @return int
 */
function umbraedit_docs_home_id() {
	$roots = umbraedit_docs_root_pages();
	return $roots ? $roots[0]->ID : 0;
}

/**
 * Return the documentation home URL.
 *
 * Falls back to the post type archive, then the site home, so the navbar
 * brand and breadcrumbs always have a target.
 *
 * @return string
 */
function umbraedit_docs_home_url() {
	$home_id = umbraedit_docs_home_id();
	if ( $home_id ) {
		return get_permalink( $home_id );
	}
	$archive = get_post_type_archive_link( 'docs' );
	if ( $archive ) {
		return $archive;
	}
	return home_url( '/' );
}

/**
 * Fetch all docs posts in a single query and build a children map.
 *
 * This replaces multiple get_posts() calls with a single query, dramatically
 * reducing database queries for the nav tree generation.
 *
 * @return array Map of parent_id => array of child WP_Post objects.
 */
function umbraedit_docs_get_children_map() {
	$cache_key = 'umbraedit_docs_children_map';
	$cached    = get_transient( $cache_key );

	if ( false !== $cached ) {
		return $cached;
	}

	$all_docs = get_posts(
		array(
			'post_type'      => 'docs',
			'posts_per_page' => -1,
			'orderby'        => 'menu_order title',
			'order'          => 'ASC',
		)
	);

	$children_map = array();
	foreach ( $all_docs as $doc ) {
		$parent_id = (int) $doc->post_parent;
		if ( ! isset( $children_map[ $parent_id ] ) ) {
			$children_map[ $parent_id ] = array();
		}
		$children_map[ $parent_id ][] = $doc;
	}

	set_transient( $cache_key, $children_map, HOUR_IN_SECONDS );
	return $children_map;
}

/**
 * Get the children map, clearing cache if needed.
 *
 * @return array
 */
function umbraedit_docs_get_children_map_cached() {
	return umbraedit_docs_get_children_map();
}

/**
 * Return the child docs of a given parent id from the cached children map.
 *
 * @param int $parent_id Parent post id.
 * @return WP_Post[]
 */
function umbraedit_docs_children( $parent_id ) {
	$children_map = umbraedit_docs_get_children_map_cached();
	return $children_map[ (int) $parent_id ] ?? array();
}

/**
 * Render one level of the navigation tree as nested <ul> markup.
 *
 * Uses a transient cache to avoid repeated database queries for the nav tree.
 * The cache is keyed by the parent, current page ID and depth, and is
 * invalidated when a docs post is created, updated, or deleted.
 *
 * @param int $parent_id     Parent id (0 for top level).
 * @param int $current_id    The currently viewed doc id, to mark the active branch.
 * @param int $depth         Current recursion depth (for indentation/limits).
 * @return string HTML.
 */
function umbraedit_docs_render_nav( $parent_id = 0, $current_id = 0, $depth = 0 ) {
	// Cache key must include the parent: each branch at the same depth has
	// different children and must not share cached markup.
	$cache_key = 'umbraedit_docs_nav_' . (int) $parent_id . '_' . (int) $current_id . '_' . (int) $depth;
	$cached    = get_transient( $cache_key );

	if ( false !== $cached ) {
		return $cached;
	}

	$children = umbraedit_docs_children( $parent_id );
	if ( empty( $children ) ) {
		return '';
	}

	// The docs home post is omitted from the sidebar: it is reachable via
	// the navbar brand and the "Docs" breadcrumb instead, keeping the tree
	// focused on the content sections.
	$hidden_id = ( 0 === (int) $depth ) ? umbraedit_docs_home_id() : 0;

	$out  = '<ul class="umbra-docs-nav-list umbra-docs-nav-depth-' . esc_attr( $depth ) . '">';
	foreach ( $children as $child ) {
		if ( $hidden_id && (int) $child->ID === (int) $hidden_id ) {
			continue;
		}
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

	// Cache for 1 hour. Invalidated by umbraedit_docs_invalidate_nav_cache().
	set_transient( $cache_key, $out, HOUR_IN_SECONDS );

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

	// Docs home (first top-level docs page).
	$home_url = umbraedit_docs_home_url();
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

/**
 * Invalidate the nav tree cache when a docs post is created, updated, or deleted.
 *
 * Hooked to 'save_post', 'delete_post', and 'trashed_post' for the 'docs' post type.
 *
 * @param int          $post_id Post id.
 * @param WP_Post|null $post    Post object when supplied by the hook.
 */
function umbraedit_docs_invalidate_nav_cache( $post_id, $post = null ) {
	if ( ! $post instanceof WP_Post ) {
		$post = get_post( $post_id );
	}
	if ( ! $post || 'docs' !== $post->post_type ) {
		return;
	}

	// Delete every cached nav fragment (current_id/depth combinations), plus
	// the cached children map.
	global $wpdb;
	$prefix      = $wpdb->esc_like( '_transient_umbraedit_docs_nav_' );
	$timeout     = $wpdb->esc_like( '_transient_timeout_umbraedit_docs_nav_' );
	$wpdb->query( $wpdb->prepare( "DELETE FROM {$wpdb->options} WHERE option_name LIKE %s OR option_name LIKE %s", $prefix . '%', $timeout . '%' ) );

	delete_transient( 'umbraedit_docs_children_map' );
}
add_action( 'save_post', 'umbraedit_docs_invalidate_nav_cache', 10, 3 );
add_action( 'delete_post', 'umbraedit_docs_invalidate_nav_cache', 10, 1 );
add_action( 'trashed_post', 'umbraedit_docs_invalidate_nav_cache', 10, 1 );