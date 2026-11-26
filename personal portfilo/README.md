# Khawar Meherban Portfolio

A responsive, accessible personal portfolio built with semantic HTML, Tailwind CSS Browser CDN, custom CSS, vanilla JavaScript modules, and Anime.js v4.

## Run locally

From this directory:

```powershell
python -m http.server 8080
```

Open `http://localhost:8080`.

## Customize content

Edit `js/data.js` for:

- personal details and social links
- availability status
- experience entries
- skills
- projects
- education
- certificates and learning links
- community content
- current interests
- Formspree endpoint

Certificate cards and their verification/course links are configured in `js/data.js`. Files linked from the portfolio are stored in `assets/certificates/`. One supplied scan is deliberately not copied because it contains a government ID number.

Replace `assets/cv/Khawar-Meherban-CV.txt` with a PDF or another CV format and update the download link in `index.html`.

Replace `assets/images/khawar-meherban.png` with an optimized portrait.

## Contact form

Create a Formspree form and set `personal.formspreeEndpoint` in `js/data.js`. Until configured, the form clearly reports that no submission can be sent.

## Deployment

### GitHub Pages

1. Commit and push this folder to a repository.
2. Open repository Settings > Pages.
3. Select the branch and `/ (root)` folder.
4. Save and wait for the GitHub Pages URL.

### Netlify

Drag and drop the folder into Netlify Drop or connect the repository. Publish directory: the portfolio folder root.

### Custom domain

Configure DNS with GitHub Pages or Netlify according to the selected host, then replace `https://example.com/` in `index.html`, `robots.txt`, and `sitemap.xml`.
