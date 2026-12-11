# VitoCanvas-Updates
Official VitoCanvas application updates

This public repository distributes code-only updates for the VitoCanvas Windows owner application. It is not the customer storefront.

## Update feed
Configure the installed VitoCanvas updater with `roarvvd-lab/VitoCanvas-Updates`. It checks the latest stable GitHub Release at startup. Releases must use a tag such as `v10.0.0` and contain exactly one asset named `VitoCanvas-Update.zip` with a GitHub SHA-256 asset digest. The ZIP manifest must match the tag version.

## Initial release package
The prepared v10.0.0 archive has SHA-256 `3c579074450b57c83a9bcb278d412d361eccefb16a0dba6ae48b2a1dfbb8c9ea`. Publish it as a stable release asset, not as a source-code archive. This documentation does not indicate that the release has been published.

## Privacy and release security
Never upload the private Windows installer, private catalog, generated owner index.html, original art, books, payment credentials or customer records here. Application releases contain executable code; restrict repository write access and use multi-factor authentication. Publish only reviewed and tested packages. The owner application's inventory remains local. Customer storefront hosting is separate.
