# Native-only process policy regression

In an isolated temporary copy of the product, replace `src/app_access_config.sapp`
with this fixture, copy `main.sapp` to the product root, materialize dependencies,
and run that main using the project PBLang runtime. Never replace a live policy.
The test requires exactly two allowlisted native-only descriptors on repeated
list calls, while the internal metadata tools and unauthenticated identity call
remain denied. The ordinary catalog does not contain these two descriptors.
