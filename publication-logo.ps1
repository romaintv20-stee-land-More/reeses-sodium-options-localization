$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$out=Join-Path $root 'publication-1.0.0-beta.1'
New-Item -ItemType Directory -Force $out|Out-Null
$b=New-Object System.Drawing.Bitmap 800,800
$g=[Drawing.Graphics]::FromImage($b)
$g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
function Brush($c){New-Object Drawing.SolidBrush ([Drawing.ColorTranslator]::FromHtml($c))}
function Pen($c,$w){$p=New-Object Drawing.Pen ([Drawing.ColorTranslator]::FromHtml($c)),([single]$w);$p.StartCap=[Drawing.Drawing2D.LineCap]::Round;$p.EndCap=[Drawing.Drawing2D.LineCap]::Round;$p}
function Rounded($x,$y,$w,$h,$r,$color){
 $p=New-Object Drawing.Drawing2D.GraphicsPath
 $d=2*$r
 $p.AddArc($x,$y,$d,$d,180,90);$p.AddArc($x+$w-$d,$y,$d,$d,270,90);$p.AddArc($x+$w-$d,$y+$h-$d,$d,$d,0,90);$p.AddArc($x,$y+$h-$d,$d,$d,90,90);$p.CloseFigure()
 $br=Brush $color;$g.FillPath($br,$p);$br.Dispose();$p.Dispose()
}
$g.Clear([Drawing.ColorTranslator]::FromHtml('#142536'))
# Two original overlapping panels: settings, then language.
Rounded 115 118 456 388 52 '#0D1927'
Rounded 100 100 456 388 52 '#326682'
Rounded 115 115 426 358 38 '#254C67'
$pen=Pen '#C3DBE7' 16
foreach($yy in @(187,291,395)){$g.DrawLine($pen,165,$yy,478,$yy)}
$pen.Dispose()
foreach($v in @(@(245,187),@(405,291),@(302,395))){
 $br=Brush '#0F253A';$g.FillEllipse($br,[int]($v[0]-29),[int]($v[1]-29),58,58);$br.Dispose()
 $br=Brush '#B7E5F4';$g.FillEllipse($br,[int]($v[0]-20),[int]($v[1]-20),40,40);$br.Dispose()
}
Rounded 334 253 352 341 52 '#0D1927'
Rounded 320 236 352 341 52 '#146F70'
Rounded 333 249 326 315 39 '#168789'
# A stylized translation/globe motif, not a copied mod logo.
$pen=Pen '#E6FCF6' 13
$g.DrawEllipse($pen,416,288,158,158)
$g.DrawEllipse($pen,455,288,80,158)
$g.DrawLine($pen,419,367,571,367)
$g.DrawArc($pen,420,315,150,80,0,180)
$g.DrawArc($pen,420,339,150,80,180,180)
$pen.Dispose()
$font=New-Object Drawing.Font('Segoe UI',51,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
$fmt=New-Object Drawing.StringFormat;$fmt.Alignment=[Drawing.StringAlignment]::Center;$fmt.LineAlignment=[Drawing.StringAlignment]::Center
$br=Brush '#E7FCF9';$g.DrawString('A / Aa',$font,$br,(New-Object Drawing.RectangleF 334,450,324,91),$fmt);$br.Dispose();$font.Dispose()
$font=New-Object Drawing.Font('Segoe UI',94,[Drawing.FontStyle]::Bold,[Drawing.GraphicsUnit]::Pixel)
$br=Brush '#F4F7FA';$g.DrawString('RSO',$font,$br,(New-Object Drawing.RectangleF 50,606,700,110),$fmt)
$font.Dispose();$br.Dispose();$fmt.Dispose();$g.Dispose()
$small=New-Object Drawing.Bitmap 400,400
$gr=[Drawing.Graphics]::FromImage($small);$gr.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic;$gr.DrawImage($b,0,0,400,400)
$gr.Dispose();$small.Save((Join-Path $out 'logo-400.png'),[Drawing.Imaging.ImageFormat]::Png);$small.Dispose()
$b.Save((Join-Path $out 'logo-800.png'),[Drawing.Imaging.ImageFormat]::Png);$b.Dispose()
Write-Output 'Original logo rendered at 400 and 800 pixels; no upstream logo used.'
