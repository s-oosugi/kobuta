# Getting started with Speed Insights

This guide will help you get started with using Vercel Speed Insights on the KOBUTA PHOTO STUDIO project, showing you how to enable it, add the package to your project, deploy your app to Vercel, and view your data in the dashboard.

## Prerequisites

- A Vercel account. If you don't have one, you can [sign up for free](https://vercel.com/signup).
- A Vercel project. If you don't have one, you can [create a new project](https://vercel.com/new).
- The Vercel CLI installed. If you don't have it, you can install it using the following command:

```bash
npm i vercel
```

or using other package managers:

```bash
# Using pnpm
pnpm i vercel

# Using yarn
yarn i vercel

# Using bun
bun i vercel
```

## Step 1: Enable Speed Insights in Vercel

On the [Vercel dashboard](/dashboard), select your Project followed by the **Speed Insights** tab. You can also select the button below to be taken there. Then, select **Enable** from the dialog.

> **💡 Note:** Enabling Speed Insights will add new routes (scoped at `/_vercel/speed-insights/*`) after your next deployment.

## Step 2: Add the Speed Insights Script to Your Project

Since this is a static HTML project, you don't need to install any npm packages. Instead, you'll add the Speed Insights script directly to your HTML files.

Add the following scripts before the closing `</body>` tag in your `index.html` file:

```html
<script>
  window.si = window.si || function () { (window.siq = window.siq || []).push(arguments); };
</script>
<script defer src="/_vercel/speed-insights/script.js"></script>
```

### Example:

In your `index.html` file, locate the closing `</body>` tag and add the scripts above it:

```html
<!DOCTYPE html>
<html lang="ja">
<head>
    <!-- ... existing head content ... -->
</head>
<body>
    <!-- ... existing body content ... -->

    <script>
      window.si = window.si || function () { (window.siq = window.siq || []).push(arguments); };
    </script>
    <script defer src="/_vercel/speed-insights/script.js"></script>
</body>
</html>
```

## Step 3: Deploy Your App to Vercel

You can deploy your app to Vercel's global [CDN](/docs/cdn) by running the following command from your terminal:

```bash
vercel deploy
```

Alternatively, you can [connect your project's git repository](/docs/git#deploying-a-git-repository), which will enable Vercel to deploy your latest pushes and merges to main.

Once your app is deployed, it's ready to begin tracking performance metrics.

> **💡 Note:** If everything is set up correctly, you should be able to find the `/_vercel/speed-insights/script.js` script inside the body tag of your page.

## Step 4: View Your Data in the Dashboard

Once your app is deployed, and users have visited your site, you can view the data in the dashboard.

To do so, go to your [dashboard](/dashboard), select your project, and click the **Speed Insights** tab.

After a few days of visitors, you'll be able to start exploring your metrics. For more information on how to use Speed Insights, see [Using Speed Insights](/docs/speed-insights/using-speed-insights).

## Optional: Filter Sensitive Information from URLs

You can optionally filter sensitive information from the URL by adding a `speedInsightsBeforeSend` function to the global `window` object. The Speed Insights script will call this method before sending any data to Vercel:

```html
<script>
  window.speedInsightsBeforeSend = function(data) {
    // Remove or modify sensitive information from the URL
    if (data.url) {
      // Example: Remove query parameters
      data.url = data.url.split('?')[0];
    }
    return data;
  };
</script>
<script>
  window.si = window.si || function () { (window.siq = window.siq || []).push(arguments); };
</script>
<script defer src="/_vercel/speed-insights/script.js"></script>
```

## Privacy and Compliance

Learn more about how Vercel supports [privacy and data compliance standards](/docs/speed-insights/privacy-policy) with Vercel Speed Insights.

## Next steps

Now that you have Vercel Speed Insights set up, you can explore the following topics to learn more:

- [Learn about the Speed Insights package](/docs/speed-insights/package)
- [Learn about metrics](/docs/speed-insights/metrics)
- [Read about privacy and compliance](/docs/speed-insights/privacy-policy)
- [Explore pricing](/docs/speed-insights/limits-and-pricing)
- [Troubleshooting](/docs/speed-insights/troubleshooting)
