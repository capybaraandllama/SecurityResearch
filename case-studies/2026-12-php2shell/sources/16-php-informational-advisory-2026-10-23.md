# Informational advisory: session upload progress (CVE-2026-115560)

- URL: https://www.php.net/news/2026-10-23-1/informational-advisory-session-upload-progress
- Publisher: PHP Group
- Published: 2026-10-23
- Retrieved: 2026-12-23
- Snapshot note: Page text with site navigation stripped.

---

PHP: Informational advisory: Session upload progress 

 Downloads 

 Documentation 

 Contributing 

 Community 

 Search docs

 PHP 8.2.37, PHP 8.3.38, PHP 8.4.29, PHP 8.5.14, and PHP 8.6.1 Released! 

 Getting Started 
 Introduction 
 A simple tutorial 
 Language Reference 
 Basic syntax 
 Types 
 Variables 
 Constants 
 Expressions 
 Operators 
 Control Structures 
 Functions 
 Classes and Objects 
 Namespaces 
 Enumerations 
 Error Handling 
 Fibers 
 Generators 
 Attributes 
 References Explained 
 Predefined Variables 
 Predefined Exceptions 
 Predefined Interfaces and Classes 
 Predefined Attributes 
 Context options and parameters 
 Supported Protocols and Wrappers 

 Security 
 Introduction 
 General considerations 
 Installed as CGI binary 
 Installed as an Apache module 
 Session Security 
 Filesystem Security 
 Database Security 
 Error Reporting 
 User Submitted Data 
 Hiding PHP 
 Keeping Current 
 Features 
 HTTP authentication with PHP 
 Cookies 
 Sessions 
 Handling file uploads 
 Using remote files 
 Connection handling 
 Persistent Database Connections 
 Command line usage 
 Garbage Collection 
 DTrace Dynamic Tracing 

 Function Reference 
 Affecting PHP's Behaviour 
 Command Line Specific Extensions 
 Compression and Archive Extensions 
 Cryptography Extensions 
 Database Extensions 
 Date and Time Related Extensions 
 File System Related Extensions 
 Human Language and
 Character Encoding Support 
 Image Processing and Generation 
 Mail Related Extensions 
 Mathematical Extensions 
 Process Control Extensions 
 Other Basic Extensions 
 Other Services 
 Server Specific Extensions 
 Session Extensions 
 Text Processing 
 Variable and Type Related Extensions 
 Web Services 
 Windows Only Extensions 
 XML Manipulation 

 Keyboard Shortcuts ? 
 This help 
 j 
 Next menu item 
 k 
 Previous menu item 
 g p 
 Previous man page 
 g n 
 Next man page 
 G 
 Scroll to bottom 
 g g 
 Scroll to top 
 g h 
 Goto homepage 
 g s 
 Goto search
(current page) 
 / 
 Focus search box 

 ← Back to 2026 news archives 

 23 Oct 2026 
 Security Informational advisory: Session upload progress

 We suggest you set session.upload_progress.enabled=0 until the
 next regular bugfix release, to fully protect from an unlikely RCE vector.
 This setting was already listed as a mitigation in the
 GHSA-6wmf-4rv5-p3rp 
 advisory for CVE-2026-109619 published on Oct 21st, 2026. If you applied it
 then, keep it in place and no further action is needed.

 The issue can only occur under an unusual combination of configuration and
 application code. An application must set
 session.serialize_handler to php_binary or
 php_serialize in its configuration and then switch it to
 php at runtime with ini_set() before calling
 session_start() . Session upload progress must also still be
 enabled. Applications that never change the serialize handler at runtime can
 keep the feature enabled. Since this setup is unlikely in practice, we are
 handling it in the regular release cycle and will publish a full advisory for
 CVE-2026-115560 with the next release.

 Archives by year

 2026 

 2025 

 2024 

 2023 

 2022 

 2021 

 2020 

 2019 

 2018 

 2017 

 2016 

 2015 

 2014 

 2013 

 2012 

 2011 

 2010 

 2009 

 2008 

 2007 

 2006 

 2005 

 2004 

 2003 

 2002 

 2001 

 2000 

 1999 

 1998 

 PHP is developed and maintained by a global community of contributors.
 The PHP Foundation helps fund this work. 

 If PHP is part of your business or projects, consider sponsoring the Foundation.

 Linkedin 

 @php@fosstodon.org 

 GitHub 

 Donate 

 PHP

 My PHP.net 

 Downloads 

 Contact 

 Other PHP.net sites 

 Learn

 Documentation 

 Contributing 

 Community 

 The PHP Foundation

 About the Foundation 

 Sponsor 

 Contact 

 Legal

 Privacy policy 

 Copyright © 2001-2026 The PHP Group.

 ↑ and ↓ to navigate •
 Enter to select •
 Esc to close • / to open

 Press Enter without
 selection to search using Google
