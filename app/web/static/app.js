const API_URL = "/api/sites";
const REFRESH_INTERVAL = 5000;

const form = document.getElementById("site-form");
const input = document.getElementById("url-input");
const button = document.getElementById("add-button");
const table = document.getElementById("sites-table");
const message = document.getElementById("message");

let loading = false;
let adding = false;


function getUserId() {
    let userId = localStorage.getItem(
        "website_monitor_user_id"
    );

    if (!userId) {
        userId = crypto.randomUUID();

        localStorage.setItem(
            "website_monitor_user_id",
            userId
        );
    }

    return userId;
}


const USER_ID = getUserId();


function showMessage(text, type = "") {
    message.textContent = text;
    message.className = `message ${type}`;
}


function formatDate(value) {
    if (!value) {
        return "—";
    }

    return new Date(value).toLocaleString("ru-RU");
}


function createStatus(status) {
    const labels = {
        online: "Доступен",
        offline: "Недоступен",
        unknown: "Ожидание"
    };

    const safeStatus = Object.hasOwn(labels, status)
        ? status
        : "unknown";

    const wrapper = document.createElement("span");
    wrapper.className = `status ${safeStatus}`;

    const indicator = document.createElement("span");
    indicator.className = "indicator";
    indicator.setAttribute("aria-hidden", "true");

    const text = document.createElement("span");
    text.textContent = labels[safeStatus];

    wrapper.append(indicator, text);

    return wrapper;
}


function showTableMessage(text) {
    table.replaceChildren();

    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = 3;
    cell.textContent = text;

    row.appendChild(cell);
    table.appendChild(row);
}


function renderSites(sites) {
    table.replaceChildren();

    if (sites.length === 0) {
        showTableMessage("Пока нет добавленных сайтов");
        return;
    }

    for (const site of sites) {
        const row = document.createElement("tr");

        const urlCell = document.createElement("td");
        urlCell.textContent = site.url;

        const statusCell = document.createElement("td");

        statusCell.appendChild(
            createStatus(site.status)
        );

        const timeCell = document.createElement("td");

        timeCell.textContent = formatDate(
            site.last_checked
        );

        row.append(
            urlCell,
            statusCell,
            timeCell
        );

        table.appendChild(row);
    }
}


async function loadSites() {
    if (loading) {
        return;
    }

    loading = true;

    try {
        const response = await fetch(API_URL, {
            method: "GET",

            headers: {
                "X-User-ID": USER_ID
            },

            cache: "no-store",
            signal: AbortSignal.timeout(10000)
        });

        if (!response.ok) {
            throw new Error(
                `HTTP ${response.status}`
            );
        }

        const sites = await response.json();

        renderSites(sites);

    } catch (error) {
        console.error(error);

        showTableMessage(
            "Не удалось получить актуальные статусы"
        );

    } finally {
        loading = false;
    }
}


async function addSite(url) {
    const response = await fetch(API_URL, {
        method: "POST",

        headers: {
            "Content-Type": "application/json",
            "X-User-ID": USER_ID
        },

        body: JSON.stringify({
            url: url
        }),

        signal: AbortSignal.timeout(10000)
    });

    if (!response.ok) {
        const data = await response.json()
            .catch(() => ({}));

        const detail = typeof data.detail === "string"
            ? data.detail
            : "Не удалось добавить сайт";

        throw new Error(detail);
    }

    return response.json();
}


form.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (adding) {
        return;
    }

    const url = input.value.trim();

    if (!url) {
        showMessage(
            "Введите адрес сайта",
            "error"
        );

        return;
    }

    adding = true;
    button.disabled = true;

    showMessage("");

    try {
        const site = await addSite(url);

        showMessage(
            `Сайт ${site.url} добавлен в список`,
            "success"
        );

        input.value = "";

        await loadSites();

    } catch (error) {
        showMessage(
            error.message,
            "error"
        );

    } finally {
        adding = false;
        button.disabled = false;
    }
});


loadSites();

setInterval(
    loadSites,
    REFRESH_INTERVAL
);