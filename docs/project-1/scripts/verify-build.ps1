# CraftEgon Corporate Services - Automated Build, SEO, Asset & Rules Verifier
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " CRAFTEGON CORPORATE SERVICES - AUTOMATED VERIFICATION" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

$workspaceRoot = $PSScriptRoot | Split-Path -Parent
Write-Host "Workspace Root: $workspaceRoot" -ForegroundColor Yellow

$htmlFiles = Get-ChildItem -Path $workspaceRoot -Filter "*.html" -Recurse | Sort-Object FullName
Write-Host "Found $($htmlFiles.Count) HTML files to verify." -ForegroundColor Yellow

$passed = 0
$failed = 0
$totalLinks = 0
$ogImagesSeen = @{}
$baselineNavLinks = $null
$baselineFooterLinks = $null
$indexableUrls = @()

$requiredMetaTags = @(
    @{ Name = 'og:site_name'; Pattern = '<meta property="og:site_name" content="[^"]+">' },
    @{ Name = 'og:type'; Pattern = '<meta property="og:type" content="[^"]+">' },
    @{ Name = 'og:url'; Pattern = '<meta property="og:url" content="https://ccs\.craftegon\.com[^"]*">' },
    @{ Name = 'og:title'; Pattern = '<meta property="og:title" content="[^"]+">' },
    @{ Name = 'og:description'; Pattern = '<meta property="og:description" content="[^"]+">' },
    @{ Name = 'og:image'; Pattern = '<meta property="og:image" content="https://ccs\.craftegon\.com/[^"]+">' },
    @{ Name = 'og:image:type'; Pattern = '<meta property="og:image:type" content="image/jpeg">' },
    @{ Name = 'og:image:width'; Pattern = '<meta property="og:image:width" content="1200">' },
    @{ Name = 'og:image:height'; Pattern = '<meta property="og:image:height" content="630">' },
    @{ Name = 'og:image:alt'; Pattern = '<meta property="og:image:alt" content="[^"]+">' },
    @{ Name = 'twitter:card'; Pattern = '<meta name="twitter:card" content="summary_large_image">' },
    @{ Name = 'twitter:title'; Pattern = '<meta name="twitter:title" content="[^"]+">' },
    @{ Name = 'twitter:description'; Pattern = '<meta name="twitter:description" content="[^"]+">' },
    @{ Name = 'twitter:image'; Pattern = '<meta name="twitter:image" content="https://ccs\.craftegon\.com/[^"]+">' },
    @{ Name = 'twitter:image:alt'; Pattern = '<meta name="twitter:image:alt" content="[^"]+">' }
)

foreach ($file in $htmlFiles) {
    $relativePath = $file.FullName.Substring($workspaceRoot.Length).Replace('\', '/')
    $content = [System.IO.File]::ReadAllText($file.FullName, [System.Text.Encoding]::UTF8)
    $is404 = ($file.Name -eq '404.html')
    $pageErrors = 0

    # 1. Doctype
    if ($content -notmatch '<!DOCTYPE html>') {
        Write-Host "[-] ${relativePath} - Missing <!DOCTYPE html>" -ForegroundColor Red
        $pageErrors++
    }

    # 2. Title & Description
    if ($content -notmatch '<title>(.+?)</title>') {
        Write-Host "[-] ${relativePath} - Missing <title>" -ForegroundColor Red
        $pageErrors++
    }
    if ($content -notmatch '<meta name="description" content="(.+?)">') {
        Write-Host "[-] ${relativePath} - Missing meta description" -ForegroundColor Red
        $pageErrors++
    }

    # 3. Canonical URL
    $canonMatch = [regex]::Match($content, '<link rel="canonical" href="(https://ccs\.craftegon\.com[^"]*)">')
    if (-not $canonMatch.Success) {
        Write-Host "[-] ${relativePath} - Missing or invalid canonical URL" -ForegroundColor Red
        $pageErrors++
    } elseif (-not $is404) {
        $indexableUrls += $canonMatch.Groups[1].Value
    }

    # 4. noindex on 404
    if ($is404 -and $content -notmatch '<meta name="robots" content="noindex') {
        Write-Host "[-] ${relativePath} - Missing noindex meta tag" -ForegroundColor Red
        $pageErrors++
    }

    # 5. Required OG & Twitter tags
    foreach ($tag in $requiredMetaTags) {
        if ($content -notmatch $tag.Pattern) {
            Write-Host "[-] ${relativePath} - Missing or invalid meta tag: $($tag.Name)" -ForegroundColor Red
            $pageErrors++
        }
    }

    # 6. OG image asset check (exists, 1200x630, <160KB, unique across indexable pages)
    $ogMatch = [regex]::Match($content, '<meta property="og:image" content="https://ccs\.craftegon\.com(/[^"?]+)(?:\?[^"]*)?">')
    if ($ogMatch.Success) {
        $ogRel = $ogMatch.Groups[1].Value
        $ogDisk = Join-Path $workspaceRoot ($ogRel.TrimStart('/').Replace('/', '\'))
        if (-not (Test-Path $ogDisk)) {
            Write-Host "[-] ${relativePath} - Missing og:image on disk: $ogRel" -ForegroundColor Red
            $pageErrors++
        } else {
            $fi = Get-Item $ogDisk
            if ($fi.Length -ge 163840) {
                Write-Host "[-] ${relativePath} - og:image >= 160 KB ($($fi.Length) bytes): $ogRel" -ForegroundColor Red
                $pageErrors++
            }
            $img = [System.Drawing.Image]::FromFile($ogDisk)
            try {
                if ($img.Width -ne 1200 -or $img.Height -ne 630) {
                    Write-Host "[-] ${relativePath} - og:image dimensions $($img.Width)x$($img.Height) != 1200x630: $ogRel" -ForegroundColor Red
                    $pageErrors++
                }
            } finally {
                $img.Dispose()
            }
            if (-not $is404) {
                if ($ogImagesSeen.ContainsKey($ogRel)) {
                    Write-Host "[-] ${relativePath} - Duplicate og:image $ogRel (already used by $($ogImagesSeen[$ogRel]))" -ForegroundColor Red
                    $pageErrors++
                } else {
                    $ogImagesSeen[$ogRel] = $relativePath
                }
            }
        }
    }

    # 7. Zero third-party Google Fonts CDN references
    if ($content -match 'fonts\.googleapis\.com|fonts\.gstatic\.com') {
        Write-Host "[-] ${relativePath} - External Google Fonts CDN reference found" -ForegroundColor Red
        $pageErrors++
    }

    # 8. Zero em/en dashes in HTML
    if ($content -match '[\u2013\u2014]') {
        Write-Host "[-] ${relativePath} - Em or en dash found in HTML" -ForegroundColor Red
        $pageErrors++
    }

    # 9. CSS links
    $cssMatches = [regex]::Matches($content, '<link rel="stylesheet" href="(/assets/css/[^"]+)"')
    foreach ($m in $cssMatches) {
        $cssPath = Join-Path $workspaceRoot ($m.Groups[1].Value.TrimStart('/').Replace('/', '\'))
        if (-not (Test-Path $cssPath)) {
            Write-Host "[-] ${relativePath} - Missing CSS file: $($m.Groups[1].Value)" -ForegroundColor Red
            $pageErrors++
        }
    }

    # 10. JS scripts
    $jsMatches = [regex]::Matches($content, '<script src="(/assets/js/[^"]+)"></script>')
    foreach ($m in $jsMatches) {
        $jsPath = Join-Path $workspaceRoot ($m.Groups[1].Value.TrimStart('/').Replace('/', '\'))
        if (-not (Test-Path $jsPath)) {
            Write-Host "[-] ${relativePath} - Missing JS file: $($m.Groups[1].Value)" -ForegroundColor Red
            $pageErrors++
        }
    }

    # 11. JSON-LD local asset URLs (e.g. logo)
    $jsonLdAssets = [regex]::Matches($content, '"logo"\s*:\s*"https://ccs\.craftegon\.com(/[^"?]+)"')
    foreach ($m in $jsonLdAssets) {
        $assetPath = Join-Path $workspaceRoot ($m.Groups[1].Value.TrimStart('/').Replace('/', '\'))
        if (-not (Test-Path $assetPath)) {
            Write-Host "[-] ${relativePath} - Missing JSON-LD asset on disk: $($m.Groups[1].Value)" -ForegroundColor Red
            $pageErrors++
        }
    }

    # 12. <img> width/height and existence checks
    $imgTags = [regex]::Matches($content, '<img\b[^>]*>')
    foreach ($m in $imgTags) {
        $tag = $m.Value
        if ($tag -notmatch '\bwidth=' -or $tag -notmatch '\bheight=') {
            Write-Host "[-] ${relativePath} - <img> missing width/height: $tag" -ForegroundColor Red
            $pageErrors++
        }
        $srcMatch = [regex]::Match($tag, 'src="(/[^"?]+)"')
        if ($srcMatch.Success) {
            $imgDisk = Join-Path $workspaceRoot ($srcMatch.Groups[1].Value.TrimStart('/').Replace('/', '\'))
            if (-not (Test-Path $imgDisk)) {
                Write-Host "[-] ${relativePath} - Broken <img> src: $($srcMatch.Groups[1].Value)" -ForegroundColor Red
                $pageErrors++
            }
        }
    }

    # 13. Internal links (href="/...") and same-page anchor checks
    $linkMatches = [regex]::Matches($content, 'href="(/[^"#?]+)"')
    foreach ($m in $linkMatches) {
        $totalLinks++
        $urlPath = $m.Groups[1].Value
        $targetPath = if ($urlPath -eq '/') { Join-Path $workspaceRoot "index.html" } else { Join-Path $workspaceRoot ($urlPath.TrimStart('/').Replace('/', '\')) }
        if (-not (Test-Path $targetPath)) {
            Write-Host "[-] ${relativePath} - Broken internal link: $urlPath -> $targetPath" -ForegroundColor Red
            $pageErrors++
        }
    }
    $hashMatches = [regex]::Matches($content, 'href="#([^"]+)"')
    foreach ($m in $hashMatches) {
        $anchor = $m.Groups[1].Value
        if ($content -notmatch ("id=`"" + [regex]::Escape($anchor) + "`"")) {
            Write-Host "[-] ${relativePath} - Broken same-page anchor: #$anchor" -ForegroundColor Red
            $pageErrors++
        }
    }

    # 14. Desktop nav & footer link structure parity + parent aria-current guard
    $navMatch = [regex]::Match($content, '<nav[^>]*class="nav-desktop"[\s\S]*?</nav>')
    if (-not $navMatch.Success) {
        Write-Host "[-] ${relativePath} - Missing .nav-desktop landmark" -ForegroundColor Red
        $pageErrors++
    } else {
        $navHtml = $navMatch.Value
        $navLinks = ([regex]::Matches($navHtml, 'href="([^"]+)"') | ForEach-Object { $_.Groups[1].Value }) -join '|'
        if ($null -eq $baselineNavLinks) {
            $baselineNavLinks = $navLinks
        } elseif ($navLinks -ne $baselineNavLinks) {
            Write-Host "[-] ${relativePath} - Desktop nav differs from baseline ($navLinks vs $baselineNavLinks)" -ForegroundColor Red
            $pageErrors++
        }
        if ($relativePath -like '/services/*' -and $navHtml -match 'aria-current="page"') {
            Write-Host "[-] ${relativePath} - Parent nav link must not carry aria-current='page' on child service page" -ForegroundColor Red
            $pageErrors++
        }
    }

    if ($content -notmatch 'id="mobileDrawer"') {
        Write-Host "[-] ${relativePath} - Missing mobile drawer #mobileDrawer" -ForegroundColor Red
        $pageErrors++
    }

    $footerMatch = [regex]::Match($content, '<footer[^>]*class="site-footer"[\s\S]*?</footer>')
    if (-not $footerMatch.Success) {
        Write-Host "[-] ${relativePath} - Missing .site-footer landmark" -ForegroundColor Red
        $pageErrors++
    } else {
        $footerLinks = ([regex]::Matches($footerMatch.Value, 'href="([^"]+)"') | ForEach-Object { $_.Groups[1].Value }) -join '|'
        if ($null -eq $baselineFooterLinks) {
            $baselineFooterLinks = $footerLinks
        } elseif ($footerLinks -ne $baselineFooterLinks) {
            Write-Host "[-] ${relativePath} - Footer links differ from baseline" -ForegroundColor Red
            $pageErrors++
        }
    }

    if ($pageErrors -eq 0) {
        $passed++
    } else {
        $failed += $pageErrors
    }
}

# 15. Verify self-hosted fonts in fonts.css
$fontsCssPath = Join-Path $workspaceRoot "assets\css\fonts.css"
if (Test-Path $fontsCssPath) {
    $fontsCss = [System.IO.File]::ReadAllText($fontsCssPath, [System.Text.Encoding]::UTF8)
    $fontMatches = [regex]::Matches($fontsCss, "url\('(/assets/fonts/[^']+)'\)")
    if ($fontMatches.Count -eq 0) {
        Write-Host "[-] assets/css/fonts.css has no local woff2 references" -ForegroundColor Red
        $failed++
    } else {
        $missingFonts = 0
        foreach ($fm in $fontMatches) {
            $fDisk = Join-Path $workspaceRoot ($fm.Groups[1].Value.TrimStart('/').Replace('/', '\'))
            if (-not (Test-Path $fDisk)) {
                Write-Host "[-] Missing self-hosted font: $($fm.Groups[1].Value)" -ForegroundColor Red
                $missingFonts++
                $failed++
            }
        }
        if ($missingFonts -eq 0) {
            Write-Host "[+] Self-hosted fonts verified ($($fontMatches.Count) @font-face rules, all .woff2 present)." -ForegroundColor Green
        }
    }
} else {
    Write-Host "[-] Missing assets/css/fonts.css" -ForegroundColor Red
    $failed++
}

# 16. Verify data/*.json (UTF-8 without BOM + valid JSON)
$jsonFiles = Get-ChildItem -Path (Join-Path $workspaceRoot "data") -Filter "*.json"
foreach ($jf in $jsonFiles) {
    $bytes = [System.IO.File]::ReadAllBytes($jf.FullName)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
        Write-Host "[-] data/$($jf.Name) has UTF-8 BOM (must be UTF-8 without BOM)" -ForegroundColor Red
        $failed++
    } else {
        try {
            $null = ([System.Text.Encoding]::UTF8.GetString($bytes)) | ConvertFrom-Json
            Write-Host "[+] data/$($jf.Name) valid UTF-8 (no BOM) JSON." -ForegroundColor Green
        } catch {
            Write-Host "[-] data/$($jf.Name) invalid JSON: $($_.Exception.Message)" -ForegroundColor Red
            $failed++
        }
    }
}

# 17. Verify sitemap.xml
$sitemapPath = Join-Path $workspaceRoot "sitemap.xml"
if (Test-Path $sitemapPath) {
    $sitemap = [xml](Get-Content $sitemapPath -Raw)
    $sitemapUrls = $sitemap.urlset.url | ForEach-Object { $_.loc }
    Write-Host "[+] sitemap.xml valid with $($sitemapUrls.Count) canonical URLs." -ForegroundColor Green
    foreach ($loc in $sitemapUrls) {
        $sub = $loc.Replace("https://ccs.craftegon.com", "")
        $fPath = if ($sub -eq '' -or $sub -eq '/') { Join-Path $workspaceRoot "index.html" } else { Join-Path $workspaceRoot ($sub.TrimStart('/').Replace('/', '\')) }
        if (-not (Test-Path $fPath)) {
            Write-Host "[-] sitemap URL does not exist on disk: $loc" -ForegroundColor Red
            $failed++
        }
    }
    foreach ($iu in $indexableUrls) {
        if ($sitemapUrls -notcontains $iu) {
            Write-Host "[-] Indexable page missing from sitemap.xml: $iu" -ForegroundColor Red
            $failed++
        }
    }
} else {
    Write-Host "[-] Missing sitemap.xml" -ForegroundColor Red
    $failed++
}

# 18. Verify _headers & _redirects
$headersPath = Join-Path $workspaceRoot "_headers"
if (Test-Path $headersPath) {
    $headersText = Get-Content $headersPath -Raw
    if ($headersText -match 'fonts\.googleapis\.com|fonts\.gstatic\.com') {
        Write-Host "[-] _headers still allows third-party Google Fonts CDN" -ForegroundColor Red
        $failed++
    } elseif ($headersText -match 'Content-Security-Policy' -and $headersText -match 'Strict-Transport-Security') {
        Write-Host "[+] _headers present with tightened self-hosted CSP & HSTS." -ForegroundColor Green
    } else {
        Write-Host "[-] _headers missing CSP or HSTS" -ForegroundColor Red
        $failed++
    }
} else {
    Write-Host "[-] Missing _headers" -ForegroundColor Red
    $failed++
}

$redirectsPath = Join-Path $workspaceRoot "_redirects"
if (Test-Path $redirectsPath) {
    $redirectsText = Get-Content $redirectsPath -Raw
    if ($redirectsText -match '/api/\*' -and $redirectsText -match '/admin/\*' -and $redirectsText -match '/portal/\*') {
        Write-Host "[+] _redirects present with edge 404 blocking (/api/*, /admin/*, /portal/*)." -ForegroundColor Green
    } else {
        Write-Host "[-] _redirects missing expected edge 404 blocks" -ForegroundColor Red
        $failed++
    }
} else {
    Write-Host "[-] Missing _redirects" -ForegroundColor Red
    $failed++
}

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "SUMMARY: $passed/$($htmlFiles.Count) HTML pages passed, $totalLinks internal links checked, $($ogImagesSeen.Count) unique OG cards." -ForegroundColor Yellow
if ($failed -eq 0) {
    Write-Host "ALL STATIC, SEO, ASSET, FONT & RULES CHECKS PASSED!" -ForegroundColor Green
} else {
    Write-Host "VERIFICATION COMPLETED WITH $failed FAILURES!" -ForegroundColor Red
    exit 1
}
