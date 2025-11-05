#!/bin/bash

echo "🔍 Verifying Frontend Build..."
echo ""

# Check if dist folder exists
if [ ! -d "frontend/dist" ]; then
    echo "❌ Build folder not found. Running build..."
    cd frontend && npm run build && cd ..
fi

# Check CSS file
CSS_FILE=$(find frontend/dist/assets -name "*.css" | head -1)

if [ -z "$CSS_FILE" ]; then
    echo "❌ No CSS file found in build!"
    exit 1
fi

echo "✅ CSS file found: $CSS_FILE"
echo "   Size: $(wc -c < "$CSS_FILE") bytes"
echo ""

# Check for gradient classes
echo "🎨 Checking for gradient classes:"
if grep -q "gradient-bg" "$CSS_FILE"; then
    echo "   ✅ gradient-bg found"
else
    echo "   ❌ gradient-bg NOT found"
fi

if grep -q "gradient-blue" "$CSS_FILE"; then
    echo "   ✅ gradient-blue found"
else
    echo "   ❌ gradient-blue NOT found"
fi

if grep -q "from-indigo" "$CSS_FILE"; then
    echo "   ✅ Tailwind gradients found"
else
    echo "   ❌ Tailwind gradients NOT found"
fi

echo ""

# Check for custom gradient CSS
if grep -q "linear-gradient(135deg,#667eea,#764ba2)" "$CSS_FILE"; then
    echo "🎉 Custom gradient CSS is present!"
    echo "   Your build is correct and has all the beautiful colors!"
else
    echo "⚠️  Custom gradient CSS not found"
fi

echo ""
echo "📋 Next steps:"
echo "   1. Run: ./rebuild-frontend.sh"
echo "   2. Open: http://localhost:3000"
echo "   3. Hard refresh browser: Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (Mac)"
echo ""
