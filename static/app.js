(() => {
  "use strict";

  // Lightweight page search: filters visible table rows without another server request.
  const search = document.getElementById("globalSearch");
  if (search) {
    search.addEventListener("input", () => {
      const query = search.value.trim().toLowerCase();
      document.querySelectorAll("table tbody tr").forEach((row) => {
        row.hidden = query !== "" && !row.innerText.toLowerCase().includes(query);
      });
    });
  }

  // Fetch the signed-in employee's MongoDB notifications when the bell is clicked.
  const bell = document.getElementById("notificationButton");
  if (bell) {
    bell.addEventListener("click", async () => {
      let panel = document.getElementById("notificationPanel");
      if (panel) {
        panel.remove();
        return;
      }
      panel = document.createElement("div");
      panel.id = "notificationPanel";
      panel.className = "notification-panel";
      panel.innerHTML = '<strong>Notifications</strong><p>Loading…</p>';
      bell.parentElement.appendChild(panel);
      try {
        const response = await fetch("/api/notifications", {headers: {"Accept": "application/json"}});
        const data = await response.json();
        panel.replaceChildren();
        const heading = document.createElement("strong");
        heading.textContent = "Notifications";
        panel.appendChild(heading);
        if (!data.connected) {
          const note = document.createElement("p");
          note.textContent = data.enabled ? "MongoDB is not reachable. Check your MONGO_URI." : "Connect MongoDB to enable notifications.";
          panel.appendChild(note);
        } else if (!data.notifications.length) {
          const note = document.createElement("p");
          note.textContent = "You're all caught up.";
          panel.appendChild(note);
        } else {
          data.notifications.forEach((item) => {
            const card = document.createElement("article");
            const title = document.createElement("b");
            title.textContent = item.title;
            const message = document.createElement("p");
            message.textContent = item.message;
            card.append(title, message);
            panel.appendChild(card);
          });
        }
      } catch (_) {
        panel.textContent = "Could not load notifications. Please try again.";
      }
    });
    document.addEventListener("click", (event) => {
      const panel = document.getElementById("notificationPanel");
      if (panel && !panel.contains(event.target) && !bell.contains(event.target)) panel.remove();
    });
  }
})();
