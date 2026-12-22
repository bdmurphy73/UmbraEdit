<?php
/**
 * Plugin Name:       UmbraEdit Docs
 * Plugin URI:        https://github.com/bdmurphy73/UmbraEdit
 * Description:       WordPress-native documentation system for UmbraEdit. Registers a `docs` custom post type and renders documentation pages with a novelwriter.io-style layout (top navbar, left navigation tree, breadcrumbs, content). Designed to coexist with any theme (e.g. Frost) — only documentation pages use this layout.
 * Version:           1.1.0
 * Author:            B.D. Murphy / UmbraEdit contributors
 * License:           GPL-3.0-or-later
 * Text Domain:       umbraedit-docs
 *
 * Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit; // Exit if accessed directly.
}

define( 'UMBRAEDIT_DOCS_VERSION', '1.1.0' );
define( 'UMBRAEDIT_DOCS_PATH', plugin_dir_path( __FILE__ ) );
define( 'UMBRAEDIT_DOCS_URL', plugin_dir_url( __FILE__ ) );

/**
 * The documentation custom post type.
 *
 * Registered with hierarchical support so parent/child docs form the left
 * navigation tree, and REST-enabled so the Sphinx build can push content.
 */
function umbraedit_docs_register_post_type() {
	$labels = array(
		'name'          => __( 'Documentation', 'umbraedit-docs' ),
		'singular_name' => __( 'Doc Page', 'umbraedit-docs' ),
		'add_new'       => __( 'Add New Doc', 'umbraedit-docs' ),
		'add_new_item'  => __( 'Add New Doc Page', 'umbraedit-docs' ),
		'edit_item'     => __( 'Edit Doc Page', 'umbraedit-docs' ),
		'view_item'     => __( 'View Doc Page', 'umbraedit-docs' ),
		'search_items'  => __( 'Search Docs', 'umbraedit-docs' ),
		'not_found'     => __( 'No doc pages found', 'umbraedit-docs' ),
	);

	// Documentation lives under the site's /edit/docs URL (the legacy
	// page deployment is replaced by this post type). Override with the
	// UMBRAEDIT_DOCS_SLUG constant if the docs ever move elsewhere.
	$rewrite_slug = defined( 'UMBRAEDIT_DOCS_SLUG' ) ? UMBRAEDIT_DOCS_SLUG : 'edit/docs';

	register_post_type(
		'docs',
		array(
			'labels'              => $labels,
			'public'              => true,
			'publicly_queryable'  => true,
			'show_ui'             => true,
			'show_in_menu'        => true,
			'show_in_rest'        => true,   // Enable the REST API for deployment.
			'query_var'           => true,
			'rewrite'             => array(
				'slug'       => $rewrite_slug,
				'with_front' => false,
			),
			'capability_type'     => 'page',
			'has_archive'         => true,
			'hierarchical'        => true,   // Parent/child docs form the nav tree.
			'menu_position'       => 20,
			'menu_icon'           => 'dashicons-book',
			'supports'            => array( 'title', 'editor', 'thumbnail', 'page-attributes', 'custom-fields' ),
			'exclude_from_search' => false,
		)
	);
}
add_action( 'init', 'umbraedit_docs_register_post_type' );

/**
 * Flush rewrite rules on activation so /docs/ (or the configured slug) resolves.
 */
function umbraedit_docs_activate() {
	umbraedit_docs_register_post_type();
	flush_rewrite_rules();
}
register_activation_hook( __FILE__, 'umbraedit_docs_activate' );

/**
 * Enqueue the documentation layout CSS and the nav-tree builder.
 */
function umbraedit_docs_enqueue_assets() {
	wp_enqueue_style(
		'umbraedit-docs',
		UMBRAEDIT_DOCS_URL . 'assets/docs.css',
		array(),
		UMBRAEDIT_DOCS_VERSION
	);
}
add_action( 'wp_enqueue_scripts', 'umbraedit_docs_enqueue_assets' );

/**
 * Handles of stylesheets that are allowed to load on documentation pages.
 * Everything else (theme styles, third-party plugin styles) is dequeued so the
 * docs layout is fully self-contained and cannot be broken by the active theme.
 *
 * @return string[]
 */
function umbraedit_docs_allowed_styles() {
	$allowed = array( 'umbraedit-docs' );
	/**
	 * Filter the list of style handles allowed on documentation pages.
	 *
	 * @param array $allowed Style handles to keep.
	 */
	return apply_filters( 'umbra_docs_allowed_styles', $allowed );
}

/**
 * On documentation pages, dequeue every stylesheet except the allowed ones so
 * no theme CSS leaks into the self-contained docs layout.
 *
 * Runs at a late priority so it observes styles the theme/plugins enqueued.
 */
function umbraedit_docs_isolate_styles() {
	if ( ! is_singular( 'docs' ) ) {
		return;
	}

	global $wp_styles;
	if ( ! $wp_styles instanceof WP_Styles ) {
		return;
	}

	$allowed = umbraedit_docs_allowed_styles();

	foreach ( $wp_styles->queue as $handle ) {
		if ( in_array( $handle, $allowed, true ) ) {
			continue;
		}
		wp_dequeue_style( $handle );

		// Also remove from the printed set in case it was already output.
		$done_key = array_search( $handle, $wp_styles->done, true );
		if ( false !== $done_key ) {
			unset( $wp_styles->done[ $done_key ] );
		}
	}
}
add_action( 'wp_enqueue_scripts', 'umbraedit_docs_isolate_styles', 9999 );

require_once UMBRAEDIT_DOCS_PATH . 'includes/nav-tree.php';

/**
 * Use the plugin's documentation template for single `docs` pages, overriding
 * the active theme so the novelwriter.io-style layout is used regardless of
 * the theme (e.g. Frost).
 *
 * @param string $template The resolved template path.
 * @return string
 */
function umbraedit_docs_template( $template ) {
	if ( is_singular( 'docs' ) ) {
		$doc_template = UMBRAEDIT_DOCS_PATH . 'templates/single-docs.php';
		if ( file_exists( $doc_template ) ) {
			return $doc_template;
		}
	}
	return $template;
}
add_filter( 'template_include', 'umbraedit_docs_template' );

/**
 * Redirect the docs archive to the documentation home page.
 *
 * The first top-level docs page (the "User Guide" overview) is the docs
 * home; the raw post type archive is not part of the documentation layout,
 * so it redirects there instead of rendering a theme-styled post list.
 */
function umbraedit_docs_archive_redirect() {
	if ( ! is_post_type_archive( 'docs' ) ) {
		return;
	}
	$roots = umbraedit_docs_root_pages();
	if ( $roots ) {
		wp_redirect( get_permalink( $roots[0]->ID ), 302 );
		exit;
	}
}
add_action( 'template_redirect', 'umbraedit_docs_archive_redirect' );

/**
 * Body class hook so the docs layout can opt out of theme wrappers if needed.
 */
function umbraedit_docs_body_class( $classes ) {
	if ( is_singular( 'docs' ) || is_post_type_archive( 'docs' ) ) {
		$classes[] = 'umbraedit-docs-page';
	}
	return $classes;
}
add_filter( 'body_class', 'umbraedit_docs_body_class' );