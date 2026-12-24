# PHP 8 changelog: security entries 8.5.12 to 8.5.14 (excerpt)

- URL: https://www.php.net/ChangeLog-8.php
- Publisher: PHP Group
- Published: continuous (page retrieved 2026-12-23)
- Retrieved: 2026-12-23
- Snapshot note: EXCERPT. Only the first 90 lines of each of the 8.5.12, 8.5.13 and 8.5.14 sections are kept, which is where the security fixes are listed.

---

```
Version 8.5.12

 22 Oct 2026 
 Core:

 Fixed GHSA-w8hw-w9fx-j79w , GHSA-6wmf-4rv5-p3rp (Avoid state corruption via bailout).

 Fixed bug GH-23644 (Optimizer leaves a constant-vs-constant comparison unfolded, crashing the VM in zval_undefined_cv).

 Fixed OSS-Fuzz 532353396 (assertion failure with static type).

 Fix GH-23662 (Avoid NAN warning in print_r()).

 Fix GH-21999 : GC inconsistency with lazy object, var_dump(), and object comparison.

 Fixed OSS-Fuzz #536440507 (Immutable class incorrect assertion).

 Fixed AVX being reported as supported when the OS has not enabled AVX state.

 Fixed GH-23980 (ZEND_ASSERT violation @ ZEND_INCLUDE_OR_EVAL).

 Fixed use-after-free when a dl()-loaded extension declares a frameless function and a later request calls it.

 Fixed System V shared memory emulation for Windows attaching segments past the end of their mapping.

 Fixed exception thrown by destructor during GC in a Fiber not being rethrown into the frame that triggered the GC.

 BCMath:

 Fixed BcMath\Number results that truncate to zero keeping a negative sign and comparing less than zero.

 BZ2:

 Fixed double close of the descriptor and use-after-free of the inner stream when bzopen() is given a stream resource.

 CLI:

 Fix GH-22567 (Windows ZTS CLI SAPI should refresh its TSRMLS cache during request activation).

 Fixed bug GH-23764 (Built-in server leaks a file descriptor on every HEAD request for a static file).

 Fixed crash in the built-in server when a client is reset before being accepted.

 Fixed the built-in server truncating an error page and leaking its unsent part after a partial socket write.

 DOM:

 Fixed use-after-free when re-constructing a DOMXPath whose php:function registrations are freed while still reachable from the cycle collector.

 Fixed Dom\HTMLDocument::getElementById() not finding ids of SVG and MathML elements.

 Fixed Dom\HTMLDocument giving attributes the namespace of their element when a fragment is parsed with an xlink, xml or xmlns context element.

 Fixed bug GH-23887 (Dom\HTMLCollection::namedItem() assertion failure, hang, or missed first element).

 Fixed DOMXPath and Dom\XPath losing the context node and in-scope namespaces of an evaluation after a php:function() callback evaluated another expression on the same object.

 FFI:

 Fixed crashes with FFI callbacks created from __call() trampolines and array callables whose object is released.

 FTP:

 Fixed bug GH-23619 (cryptic error on servers that don't support TLS session resumption on data connection).

 GD:

 Fixed undefined behavior with GD2 images with `INT_MAX`-sized chunks.

 Fixed undefined behavior with GIFs with problematic LZW compression data.

 Intl:

 Fixed cloning IntlDateFormatter and MessageFormatter losing PHP-side state such as dateType, timeType, calendar and the message pattern.

 Fixed a crash when converting with a cloned UConverter that uses toUCallback/fromUCallback.

 Fixed Collator attribute and strength methods not rejecting an unconstructed Collator.

 Fixed crash in intl_error_set_custom_msg() without an active call frame.

 Fixed grapheme_strstr() and grapheme_stristr() returning incorrect substrings when supplementary characters precede the match.

 Fixed grapheme_strstr() and grapheme_strpos() missing canonically equivalent matches, and grapheme searches reporting ICU errors for empty haystacks.

 Fixed grapheme_strrpos() and grapheme_strripos() skipping overlapping matches when using a negative offset.

 Fixed IntlDateFormatter::parse(), localtime() and parseToCalendar() treating the offset as UTF-16 code units instead of bytes.

 Lexbor:

Version 8.5.13

 19 Nov 2026 
 Core:

 Fixed bug GH-24184 (System ID not being reinitialized after an Apache graceful restart, potentially causing incompatible OPcache file cache entries to be reused).

 Fixed memory leak when an exception already contains the pending exception in its previous chain.

 Fixed bug GH-23979 (Nullsafe operator must not flush delayed oplines of an enclosing function).

 Fixed memory manager keeping a block reallocated to exactly the size of the next smaller bin in its larger bin, which efree_size() then freed into the wrong one.

 Fixed bug GH-24081 (User opcode handlers resume execution against a stale frame under ZEND_VM_KIND_TAILCALL).

 Fixed bug GH-24218 (Invalid opcode for count() of a literal array without SCCP).

 Fix throwing behaviour with recursive arrays in VM.

 Fixed skipped catch block when switching fibers during exception unwinding (Nicolas Grekas)

 Fix escape analysis for objects implementing ArrayAccess.

 Fix UAF for resolved callable zval.

 Fix memory leak for nested HTTP calls.

 Fix function and constant imports in compile_to_ast and add support for grouping.

 Fixed bug GH-24668 (zend_set_local_var() leaks the previous value of an existing CV).

 Fixed unmapping of an unrelated range when the aligned chunk mmap fails (Marti2203).

 Fixed AST printing dropping final on class constants and properties, and abstract on properties.

 Fixed AST export of readonly anonymous classes dropping the readonly modifier.

 Fixed memory leak of a duplicate named argument in new in initializer.

 Fixed bug GH-25061 ($x = $x - 1 on null is optimized to PRE_DEC).

 Fixed first-class callables to static methods in trait constant expressions resolving to the method of the first using class and bypassing visibility checks.

 Fixed GHSA-8mjj-2r7p-4hg2 (Use-after-free in magic method backtraces can lead to remote code execution). (CVE-2026-129474)

 Fixed GHSA-2fjv-p558-g82m (Use-after-free via repopulation of last_fatal_error_backtrace global after shutdown). (CVE-2026-129182)

 CGI:

 Fixed GHSA-5j3f-64r7-f564 (PHP-CGI out-of-bounds read and write during PATH_INFO correction). (CVE-2026-129538)

 CLI:

 Fixed bug GH-24697 (PHP_HTTP_PARSER_STRICT build option doesn't work).

 Fixed bug GH-9670 (List -C and -q in the CLI help).

 COM:

 Fixed bug GH-25008 (com_event_sink() and com_print_typeinfo() crash resolving an event source with no loaded typelib).

 Curl:

 Fix use-after-free of CURLOPT_STDERR stream on cloned curl handle.

 Fix UAF on clone due to callback data pointer mismatch.

 Date:

 Fixed bug GH-20503 (Assertion failure with ext/date DateInterval property hash construction).

 Fixed bug GH-24350 (MINIT reads a stale external tz database after an in-process module restart).

 Fixed GHSA-gr4f-wgx5-jpfv (Timezone cache use-after-free can lead to remote code execution). (CVE-2026-129496)

 DBA:

 Fixed bug GH-24641 (ndbm backend never checks dbm_open() return value, NULL deref on first use after a failed open).

 DOM:

 Fixed a use-after-free when reflected attribute setters replace an attribute whose child still has a live wrapper.

 Fix error paths in dom_xml_serializing_a_document_node().

 Fixed bug GH-25118 (Dom\HTMLDocument::createFromString() crash on OOM).

 Fixed GHSA-x8r7-mg3g-74hg (Double free during DOM XML serialization). (CVE-2026-129501)

 FFI:

Version 8.5.14

 17 Dec 2026 
 Apache:

 Fixed GHSA-6mvj-rw88-vq2q (PHP Apache module use-after-free during internal redirects). (CVE-2026-151113)

 Fixed GHSA-q3c8-9r63-7m6r (PHP Apache module memory corruption after an included script is aborted). (CVE-2026-150630)

 BZ2:

 Fixed a crash when opening a compress.bzip2:// stream for writing fails.

 Fixed bug GH-25903 (bzip2.decompress write filter writes past its input buffer after a data error).

 CLI:

 Fixed built-in server rejecting long request paths, or paths received in several pieces, as malformed.

 Core:

 Fixed AST printing of interface extends list as implements.

 Fixed AST printing dropping fully qualified and namespace-relative prefixes of class names in implements, catch, and trait use lists.

 Fixed AST export dropping the braces of dynamic class constant fetches.

 Fixed bug GH-25238 (ReflectionProperty::isInitialized() skips lazy init once cached).

 Fixed bug GH-25265 (Misaligned read for virtual internal props in hooked subclass).

 Fixed bug GH-25302 (Use-after-free in zend_compile_const_decl() with OPcache during concurrent compilation).

 Fixed use-after-free when the error handler releases a string while an "Illegal string offset" warning is raised for its offset in a read, ?? or nested isset()/empty().

 Fixed AST printing dropping readonly on promoted constructor parameters.

 Fixed bug GH-25311 (Assertion ret == SUCCESS in array_map()/array_filter() after delayed out-of-memory).

 Fixed AST export of by-reference property hooks.

 Fixed object_properties_load() adding integer keys to property tables, which made the properties unreadable and clone hit an assertion.

 Fixed bug GH-25571 (Incorrect null handlers when generating unspecialized Zend VMs).

 Fixed propagation of public(set) of readonly trait property.

 Fixed bug GH-25313 (Assertion !EG(exception) in ZEND_FE_FREE when unpacking a generator into a by-ref parameter throws).

 Fix OSS-Fuzz #588264417.

 Fixed bug GH-25788 (clone() with properties corrupts memory with JIT when __clone() keeps a reference and the result is discarded).

 Fixed bug GH-24701 (Use-after-free on typed trait constants during opcache preload).

 Fixed NULL dereference at startup when the ini file found in the search path has an absolute path exceeding MAXPATHLEN.

 Fixed null dereference in ZEND_CLONE when the clone handler throws and returns NULL.

 Fixed leak when exception is thrown from a destructor during GC.

 Fixed GHSA-626f-5vcj-8h2p (Temporary files left behind by aborted requests can fill the disk). (CVE-2024-8928)

 Fixed zend_mm_alloc_pages() not retrying the allocation after zend_mm_gc() freed pages.

 Curl:

 Fixed curl_reset() retaining CURLOPT_PRIVATE after reset.

 Date:

 Fixed truncated timezone name for UTC offsets of 100 hours or more created by DateTime::createFromFormat().

 Fixed GHSA-2cjx-4p9f-p5vq (Unbounded loop in DateTimeZone::getTransitions() can lead to denial of service). (CVE-2026-150739)

 DBA:

 Fixed dba_close() not closing a database opened with dba_popen().

 Fixed bug GH-24640 (tcadb handler allows injecting Tokyo Cabinet parameters via "#" in the path).

 DOM:

 Fixed bug GH-25306 (Assertion status == LXB_STATUS_OK in dom_parse_selector when lexbor allocation fails).

 Fixed bug GH-25305 (NULL dereference in lxb_dom_document_destroy on lexbor document init failure).

 Fixed crash when registerNodeClass() is given a class with a constant expression that cannot be evaluated; registerNodeClass() now throws the evaluation Error instead.

 Fixed a crash and a use-after-free in key() of an attribute or DTD named node map iterator that has no current item.
```
