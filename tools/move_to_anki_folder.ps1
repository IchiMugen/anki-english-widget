# Author's computers only: move the language projects to <drive>:\Anki\<Language> (decision 2026-12-03).
#   <drive>:\English\Anki Trainer  -> <drive>:\Anki\English   (same for Romanian, Korean, Serbian)
# Then re-runs the English setup (Anki add-on link, auto-sync autostart) and copies Claude Code's project
# memory to the new path. Safe to run again: what is already moved is skipped, empty old folders are removed.
#
#   powershell -ExecutionPolicy Bypass -File "<path>\tools\move_to_anki_folder.ps1"   [-DryRun]
#
# Close Anki first. Close VS Code too, otherwise the old (empty) folder stays until the next run.
param([switch]$DryRun, [switch]$Relaunched)

# run from a temp copy: this file itself lives in a folder that is about to move
if (-not $Relaunched) {
    $tmp = Join-Path $env:TEMP "et-move-to-anki.ps1"
    Copy-Item -LiteralPath $PSCommandPath -Destination $tmp -Force
    $a = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", $tmp, "-Relaunched")
    if ($DryRun) { $a += "-DryRun" }
    & powershell @a
    exit $LASTEXITCODE
}

Set-Location ($env:SystemDrive + "\")
$Langs = "English", "Romanian", "Korean", "Serbian"

function Say($m) { Write-Host $m }
function Is-Empty($p) { -not (Get-ChildItem -LiteralPath $p -Force -ErrorAction SilentlyContinue | Select-Object -First 1) }

if (Get-Process anki -ErrorAction SilentlyContinue) {
    Say "Anki is running - close it (also in the tray) and run this again."
    exit 1
}

$roots = Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Root -match '^[A-Z]:\\$' -and (Test-Path $_.Root) } |
         ForEach-Object { $_.Root }

# never put projects into a folder where the Anki program itself is installed
foreach ($r in $roots) {
    $ankiDir = Join-Path $r "Anki"
    if ((Test-Path (Join-Path $ankiDir "anki.exe")) -or (Test-Path (Join-Path $ankiDir "anki-console.exe"))) {
        $uses = $Langs | Where-Object { Test-Path -LiteralPath (Join-Path $r "$_\Anki Trainer") }
        if ($uses) {
            Say "STOP: $ankiDir is the folder of the Anki PROGRAM. Projects must not go there"
            Say "(uninstalling/updating Anki would delete them). Move Anki to C:\Program Files\Anki first."
            exit 1
        }
    }
}

# 1. stop the English auto-sync daemon and reminder (they run from the old folder)
if (-not $DryRun) {
    Get-CimInstance Win32_Process -Filter "name='wscript.exe'" |
        Where-Object { $_.CommandLine -like "*EnglishTrainerAutoSync*" } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Get-CimInstance Win32_Process -Filter "name like 'python%'" |
        Where-Object { $_.CommandLine -match 'Anki Trainer|\\Anki\\(English|Romanian|Korean|Serbian)\\' } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}

# 2. move
$englishNew = @()
foreach ($r in $roots) {
    foreach ($l in $Langs) {
        $old = Join-Path $r "$l\Anki Trainer"
        $new = Join-Path $r "Anki\$l"
        if (Test-Path -LiteralPath $old) {
            if ((Test-Path -LiteralPath $new) -and -not (Is-Empty $new)) {
                if (Is-Empty $old) { Say "already moved: $new (old empty folder will be removed)" }
                else { Say "SKIP $old : $new already exists and is not empty - check by hand"; continue }
            } elseif ($DryRun) {
                Say "would move: $old -> $new"
            } else {
                New-Item -ItemType Directory -Force (Join-Path $r "Anki") | Out-Null
                try {
                    Move-Item -LiteralPath $old -Destination $new -ErrorAction Stop
                    Say "moved: $old -> $new"
                } catch {
                    # the folder itself is held (VS Code, a terminal): move its contents
                    New-Item -ItemType Directory -Force $new | Out-Null
                    foreach ($i in Get-ChildItem -LiteralPath $old -Force) {
                        try { Move-Item -LiteralPath $i.FullName -Destination (Join-Path $new $i.Name) -ErrorAction Stop }
                        catch { Say "  could not move $($i.FullName): $($_.Exception.Message)" }
                    }
                    Say "moved contents: $old -> $new"
                }
            }
        }
        if (-not $DryRun) {
            foreach ($p in @($old, (Join-Path $r $l))) {
                if ((Test-Path -LiteralPath $p) -and (Is-Empty $p)) {
                    try { Remove-Item -LiteralPath $p -ErrorAction Stop; Say "removed empty: $p" }
                    catch { Say "old empty folder is still open somewhere (VS Code?): $p - run again after closing it" }
                }
            }
        }
        if ($l -eq "English" -and (Test-Path -LiteralPath (Join-Path $new "tools\setup_machine.py"))) { $englishNew += $new }
    }
}
if ($DryRun) { Say "dry run - nothing changed"; exit 0 }

# 3. English setup from the new place: add-on junction, auto-sync autostart, venv packages
foreach ($e in $englishNew) {
    Say "`n=== setup: $e ==="
    $py = Join-Path $e ".venv\Scripts\python.exe"
    if (-not (Test-Path $py)) { $py = "python" }
    $env:PYTHONIOENCODING = "utf-8"
    & $py (Join-Path $e "tools\setup_machine.py")
}

# 4. Claude Code project memory: <drive>--<Lang>-Anki-Trainer -> <drive>--Anki-<Lang>
$proj = Join-Path $env:USERPROFILE ".claude\projects"
if (Test-Path $proj) {
    foreach ($r in $roots) {
        $d = $r.Substring(0, 1).ToLower()
        foreach ($l in $Langs) {
            $src = Join-Path $proj "$d--$l-Anki-Trainer\memory"
            $dst = Join-Path $proj "$d--Anki-$l\memory"
            if ((Test-Path $src) -and -not (Test-Path $dst)) {
                New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
                Copy-Item -LiteralPath $src -Destination $dst -Recurse
                Say "Claude memory copied: $dst"
            }
        }
    }
}

Say "`nDone. Open VS Code / Claude Code in <drive>:\Anki\English from now on."
