# API Endpoint Prompts Documentation

This document contains all the prompts used across different API endpoints in the FastAPI server.

## 🎬 Reel Service (`/api/reel`)

### Dish Analysis Prompt
**Purpose**: Analyze uploaded food image for viral content creation
**Token Limit**: Optimized for Nova Sonic input limits

```
Identify this dish type and describe its most appealing visual elements in 1-2 sentences.
```

### Viral Prompt Templates

#### Food Transformation Category
**Compact Templates** (≤350 tokens):
- "Epic {food_item} transformation with dramatic lighting and steam effects. Viral cooking moment."
- "Transform {food_item} with golden hour lighting. Mouth-watering viral content."
- "Cinematic {food_item} reveal with satisfying textures and trending aesthetics."

**Full Templates** (>350 tokens):
- "Transform this {food_item} into a mouth-watering masterpiece with dramatic close-ups, steam effects, and golden hour lighting. Show the cooking process with quick cuts and satisfying sizzling sounds."
- "Create an epic food transformation showing {food_item} going from raw ingredients to a stunning final dish. Use dynamic camera movements, vibrant colors, and appetizing steam effects."
- "Turn this {food_item} into a viral cooking moment with dramatic lighting, slow-motion pours, and satisfying texture reveals. Make it look irresistibly delicious."

#### Lifestyle Aesthetic Category
**Compact Templates**:
- "Aesthetic lifestyle moment with soft golden lighting and Instagram vibes."
- "Cozy aesthetic scene with dreamy atmosphere and main character energy."
- "Viral lifestyle content with film grain texture and trending vibes."

**Full Templates**:
- "Transform this scene into an aesthetic lifestyle moment with soft golden lighting, dreamy atmosphere, and Instagram-worthy vibes. Add subtle motion and cinematic depth."
- "Create a viral lifestyle aesthetic with this image - soft focus backgrounds, warm lighting, and that perfect 'main character energy' feeling."
- "Turn this into a cozy, aesthetic moment with film grain texture, warm tones, and that trending 'that girl' lifestyle vibe."

#### Dramatic Reveal Category
**Compact Templates**:
- "Dramatic reveal with perfect timing and jaw-dropping transformation."
- "Epic 'wait for it' moment with cinematic buildup and viral energy."
- "Stunning transformation reveal with addictive replay value."

**Full Templates**:
- "Create a dramatic reveal moment with this image - build suspense with dynamic lighting, smooth camera movements, and a satisfying final reveal."
- "Transform this into a viral 'wait for it' moment with dramatic buildup, perfect timing, and an impressive final reveal that will make viewers replay."
- "Make this a jaw-dropping transformation with cinematic drama, perfect lighting, and that 'you won't believe what happens next' energy."

#### Trending Transition Category
**Compact Templates**:
- "Smooth viral transition with addictive flow and perfect cuts."
- "Trending transition effect with seamless morphing and viral appeal."
- "Dynamic transition video with smooth camera work and viral timing."

**Full Templates**:
- "Create a smooth, viral transition effect with this image - use popular transition techniques, perfect timing, and that satisfying flow that makes people watch on repeat."
- "Transform this into a trending transition moment with seamless morphing, dynamic movement, and those viral editing techniques everyone loves."
- "Make this a viral transition video with smooth camera work, perfect cuts, and that addictive flow that gets millions of views."

#### Satisfying Process Category
**Compact Templates**:
- "Satisfying sequence with hypnotic movements and ASMR visuals."
- "Mesmerizing process with perfect symmetry and viral satisfaction."
- "Oddly satisfying content with smooth textures and addictive loops."

**Full Templates**:
- "Turn this into a satisfying process video with smooth movements, perfect symmetry, and those oddly satisfying elements that people can't stop watching."
- "Create a mesmerizing, satisfying sequence with this image - focus on smooth textures, rhythmic movements, and that ASMR-like visual satisfaction."
- "Transform this into viral satisfying content with perfect loops, smooth transitions, and those hypnotic elements that keep viewers engaged."

### Viral Enhancement Keywords
Used for boosting prompts when token limit allows:
- "cinematic", "dramatic lighting", "golden hour", "aesthetic", "viral", "trending"
- "satisfying", "smooth transitions", "dynamic movement", "perfect timing"
- "Instagram-worthy", "TikTok-style", "YouTube Shorts", "addictive", "mesmerizing"
- "jaw-dropping", "irresistible", "hypnotic", "ASMR-like", "main character energy"

---

## 🍽️ Finishing Touch Service (`/api/finishingtouch`)

### Ingredient Suggestion Prompt
**Purpose**: Suggest ingredients and enhancements for food dishes

```
Look at this food image and suggest ingredients to enhance it.

{f"User requirements: {text}" if text else ""}

Provide a simple list of:
• Ingredients to add
• Garnishes
• Seasonings
• Quick presentation tips

Keep it concise - just list the items without detailed descriptions.
```

---

## 🎨 Plating Alignment Service (`/api/plating-alignment`)

### Plating Analysis Prompt
**Purpose**: Analyze current plating for improvement suggestions

```
Analyze this food image and provide:

DISH IDENTIFICATION: Start with the exact dish type

CURRENT STATE: Brief description of current plating and presentation

IMPROVEMENT: One key enhancement needed for better alignment/presentation

USER REQUEST: {text}

Start your response with the exact dish name. Keep total response under 100 words.
```

### Enhanced Plating Prompt
**Purpose**: Generate improved plating image with Nova Canvas

```
Professional restaurant plating of {dish_description.lower()}. {text[:200]}.

Style: Perfect alignment, optimal spacing, enhanced colors, professional garnishing, clean presentation, restaurant lighting, elevated styling, modern fine dining, top-down view.
```

---

## 🖼️ Generate Plating Image Service (`/api/generate-plating-image`)

### Dish Analysis Prompt
**Purpose**: Analyze uploaded image for plating generation

```
Analyze this food image and describe the dish in detail. Focus on:
- Type of food/cuisine
- Main ingredients visible
- Current presentation style
- Colors and textures
- Portion size

Provide a concise description in 2-3 sentences.
```

### Image Generation Prompt
**Purpose**: Generate new plating image based on analysis

```
Restaurant-style plating of {dish_summary}. {style_req}.

Professional features: sophisticated arrangement, garnishing, microgreens, elegant colors, clean presentation, proper spacing, perfect lighting, artistic sauce work, height dimension.

Style: Fine dining, top-down view, professional food photography.
```

---

## 🎯 Progress Messages for Video Generation

### Engaging Progress Messages
Used during Nova Reel video generation to keep users engaged:

- 5s: "🎬 Analyzing your image for viral potential..."
- 10s: "✨ Adding cinematic effects and dramatic lighting..."
- 15s: "🔥 Optimizing for YouTube Shorts and TikTok..."
- 20s: "🎯 Creating addictive visual elements..."
- 25s: "📱 Fine-tuning for maximum engagement..."
- 30s: "🌟 Adding that viral spark..."
- 35s: "🎨 Perfecting the aesthetic appeal..."
- 40s: "⚡ Enhancing dynamic movements..."
- 45s: "🎵 Syncing with trending vibes..."
- 50s: "🔄 Creating that 'watch again' factor..."
- 55s: "💫 Adding Instagram-worthy touches..."
- 60s: "🚀 Almost ready to go viral..."
- 70s: "🎭 Final dramatic touches..."
- 80s: "📸 Polishing for social media perfection..."
- 90s: "🔥 Your viral reel is almost ready..."
- 100s: "✨ Adding the final viral magic..."
- 110s: "🎬 Preparing your masterpiece..."
- 120s: "🌟 Just a few more seconds..."

---

## 📱 Social Media Elements

### Hashtag Categories
**Food Transformation**: #foodie, #cooking, #recipe, #foodtok, #yummy, #delicious
**Lifestyle Aesthetic**: #aesthetic, #lifestyle, #vibe, #mood, #cozy, #selfcare
**Dramatic Reveal**: #reveal, #transformation, #beforeandafter, #surprise, #wow
**Trending Transition**: #transition, #smooth, #satisfying, #edit, #creative
**Satisfying Process**: #satisfying, #oddlysatisfying, #asmr, #relaxing, #mesmerizing

**Base Hashtags**: #viral, #trending, #fyp, #foryou, #shorts

### Viral Caption Hooks
- "Wait for it... 🤯"
- "You won't believe what happens next!"
- "This is so satisfying 😍"
- "POV: You're about to be obsessed"
- "Tell me you watched this twice 👀"
- "This hits different 🔥"
- "Why is this so addictive?"
- "The way this turned out... 🤩"

---

## 🔧 Technical Considerations

### Token Limits
- **Nova Sonic**: Reduced prompts to prevent input token exceeded errors
- **Nova Reel**: 512 character limit with smart truncation
- **Nova Canvas**: 1024 character limit

### Smart Truncation Rules
1. Preserve priority viral keywords
2. Keep core message intact
3. Maintain sentence structure when possible
4. Add "..." when truncated

### Category Auto-Detection Keywords
- **Food**: "food", "cook", "recipe", "eat", "dish"
- **Lifestyle**: "aesthetic", "lifestyle", "cozy", "vibe"
- **Reveal**: "reveal", "surprise", "transform"
- **Transition**: "transition", "change", "morph"
- **Satisfying**: "satisfying", "asmr", "relaxing"

---

## 📊 Response Optimization

### Video URL Format
```
https://{S3_BUCKET_NAME}.s3.amazonaws.com/{s3_key}/output.mp4
```

### Initial Response Structure (Immediate)
```json
{
  "response": "Enhanced description with viral tips",
  "job_id": "uuid-string",
  "hashtags": ["#viral", "#trending", "#foodtok"],
  "captions": ["Wait for it... 🤯", "This hits different 🔥"],
  "processing_time": 2.1
}
```

### Progress Streaming API

#### Endpoint: `GET /api/reel/progress/{job_id}`
**Purpose**: Stream real-time progress updates via Server-Sent Events (SSE)

**Response Format**:
```json
{
  "status": "in_progress|completed|failed|timeout",
  "message": "🎬 Analyzing your image for viral potential...",
  "elapsed_time": 25,
  "progress_percentage": 45,
  "video_url": "https://bucket.s3.amazonaws.com/video/output.mp4" // Only when completed
}
```

#### Endpoint: `GET /api/reel/result/{job_id}`
**Purpose**: Get final result after completion

**Usage Example**:
```javascript
// Start generation
const response = await fetch('/api/reel', { method: 'POST', body: formData });
const { job_id } = await response.json();

// Listen for progress
const eventSource = new EventSource(`/api/reel/progress/${job_id}`);
eventSource.onmessage = (event) => {
  const progress = JSON.parse(event.data);
  updateUI(progress);
};

// Get final result
const result = await fetch(`/api/reel/result/${job_id}`);
```

### Demo Page
Visit `/reel-demo` for a complete working example of the streaming progress UI.