# PowerShell script to remove TypeScript syntax from JSX files

Get-ChildItem -Path "src" -Recurse -Include *.jsx,*.js | ForEach-Object {
    $file = $_.FullName
    $content = Get-Content $file -Raw
    
    # Remove type imports
    $content = $content -replace 'import\s+type\s+{([^}]+)}\s+from', 'import {$1} from'
    $content = $content -replace ',\s*type\s+(\w+)', ', $1'
    
    # Remove type keyword
    $content = $content -replace '\btype\s+\w+\s*=\s*[^;]+;', ''
    
    # Remove interface declarations
    $content = $content -replace 'interface\s+\w+\s*{[^}]*}', ''
    
    # Remove type annotations from variables
    $content = $content -replace '(const|let|var)\s+(\w+)\s*:\s*[^=]+\s*=', '$1 $2 ='
    
    # Remove type annotations from function parameters
    $content = $content -replace '(\w+)\s*:\s*[\w\[\]<>|&\s,]+(?=\s*[,\)])', '$1'
    
    # Remove React.forwardRef type parameters
    $content = $content -replace 'React\.forwardRef<[^>]+,\s*[^>]+>', 'React.forwardRef'
    
    # Remove generic type parameters
    $content = $content -replace 'useState<[^>]+>', 'useState'
    $content = $content -replace 'React\.\w+<[^>]+>', 'React.$1'
    
    # Remove 'as Type' casts
    $content = $content -replace '\s+as\s+\w+(\[\])?', ''
    
    # Remove Record types
    $content = $content -replace ':\s*Record<[^>]+>', ''
    
    # Clean up multiple spaces
    $content = $content -replace '\s+', ' ' -replace '\s*\n\s*\n\s*\n+', "`n`n"
    
    Set-Content $file -Value $content -NoNewline
}

Write-Host "TypeScript syntax removed from all JSX/JS files"
