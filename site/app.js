"use strict";

const postsContainer = document.querySelector("#posts");
const status = document.querySelector("#status");

function renderPost(post) {
  if (!/^(daily-\d{4}-\d{2}-\d{2}|weekly-\d{4}-W\d{2})$/.test(post.id)) {
    throw new Error("Invalid post ID");
  }
  const article = document.createElement("article");
  const image = document.createElement("img");
  image.src = `images/${post.id}.svg`;
  image.alt = `Animated card: ${post.title}`;
  image.loading = "lazy";
  const body = document.createElement("div");
  body.className = "post-body";
  const meta = document.createElement("p");
  meta.className = "eyebrow";
  meta.textContent = `${post.frequency} · ${post.date}`;
  const title = document.createElement("h3");
  title.textContent = post.title;
  const content = document.createElement("p");
  content.className = "content";
  content.textContent = post.content;
  const download = document.createElement("a");
  download.href = image.src;
  download.download = `${post.id}.svg`;
  download.textContent = "Download animated card";
  body.append(meta, title, content, download);
  article.append(image, body);
  return article;
}

fetch("posts.json")
  .then((response) => {
    if (!response.ok) throw new Error("Archive unavailable");
    return response.json();
  })
  .then((posts) => {
    if (!Array.isArray(posts)) throw new Error("Invalid archive");
    if (!posts.length) {
      status.textContent = "No drafts yet. Check back after the first scheduled run.";
      return;
    }
    const cards = posts.map(renderPost);
    postsContainer.replaceChildren(...cards);
    status.textContent = `${posts.length} draft${posts.length === 1 ? "" : "s"}`;
  })
  .catch(() => {
    status.textContent = "Could not load the archive. Please try again later.";
  });
