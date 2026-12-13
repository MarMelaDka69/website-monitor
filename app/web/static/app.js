const API_URL = "/api/sites";
const REFRESH_INTERVAL = 5000;

const form = document.getElementById("site-form");
const input = document.getElementById("url-input");
const button = document.getElementById("add-button");
const table = document.getElementById("sites-table");
const message = document.getElementById("message");

const search = document.getElementById("search-input");
const filter = document.getElementById("status-filter");
const refreshButton = document.getElementById("refresh-button");

const connectionStatus = document.getElementById(
    "connection-status"
);

const lastRefresh = document.getElementById(
    "last-refresh"
);

let sites = [];
let loading = false;
let adding = false;
let dataAvailable = false;
let pendingRefresh = false;


/* User identification */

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


/* Messages */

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


/* Connection status */

function setConnectionStatus(connected) {
    connectionStatus.replaceChildren();

    const dot = document.createElement("span");
    dot.className = "live-dot";

    connectionStatus.append(
        dot,
        connected
            ? "API подключён"
            : "Нет соединения"
    );

    connectionStatus.classList.toggle(
        "disconnected",
        !connected
    );
}


/* Statistics */

function updateStatistics() {
    const counters = {
        "total-count": sites.length,

        "online-count": sites.filter(
            site => site.status === "online"
        ).length,

        "offline-count": sites.filter(
            site => site.status === "offline"
        ).length,

        "unknown-count": sites.filter(
            site => site.status === "unknown"
        ).length
    };

    for (const [id, value] of Object.entries(counters)) {
        document.getElementById(id).textContent =
            dataAvailable ? value : "—";
    }
}


/* Status indicators */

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


/* Delete button */

function createDeleteButton(site) {
    const removeButton = document.createElement("button");

    removeButton.type = "button";
    removeButton.className = "delete-button";
    removeButton.title = "Удалить сайт";

    removeButton.setAttribute(
        "aria-label",
        `Удалить ${site.url}`
    );

    removeButton.innerHTML = `
        <svg viewBox="0 0 24 24"
             fill="none"
             stroke="currentColor"
             stroke-width="1.8"
             stroke-linecap="round"
             stroke-linejoin="round">

            <path d="M3 6h18"/>
            <path d="M8 6V4h8v2"/>
            <path d="M5 6l1 14h12l1-14"/>
            <path d="M10 10v6"/>
            <path d="M14 10v6"/>

        </svg>
    `;

    removeButton.addEventListener("click", async () => {
        if (!confirm(`Удалить сайт ${site.url}?`)) {
            return;
        }

        removeButton.disabled = true;

        try {
            await deleteSite(site.id);

            showMessage(
                `Сайт ${site.url} удалён`,
                "success"
            );

            await loadSites();

        } catch (error) {
            showMessage(error.message, "error");

        } finally {
            removeButton.disabled = false;
        }
    });

    return removeButton;
}


/* Table */

function showTableMessage(text) {
    table.replaceChildren();

    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = 5;
    cell.className = "empty-cell";
    cell.textContent = text;

    row.appendChild(cell);
    table.appendChild(row);
}


function renderSites() {
    updateStatistics();

    if (!dataAvailable) {
        showTableMessage(
            "Не удалось получить актуальные данные"
        );

        return;
    }

    const query = search.value.trim().toLowerCase();
    const selectedStatus = filter.value;

    const filteredSites = sites.filter(site => {
        const matchesSearch = site.url
            .toLowerCase()
            .includes(query);

        const matchesStatus =
            selectedStatus === "all" ||
            site.status === selectedStatus;

        return matchesSearch && matchesStatus;
    });

    table.replaceChildren();

    if (filteredSites.length === 0) {
        showTableMessage(
            sites.length === 0
                ? "Добавьте свой первый сайт"
                : "Сайты не найдены"
        );

        return;
    }

    for (const site of filteredSites) {
        const row = document.createElement("tr");

        // Website URL

        const urlCell = document.createElement("td");

        try {
            const url = new URL(site.url);

            if (!["http:", "https:"].includes(url.protocol)) {
                throw new Error("Unsupported URL");
            }

            const link = document.createElement("a");

            link.href = url.href;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.className = "site-link";
            link.textContent = site.url;

            urlCell.appendChild(link);

        } catch {
            urlCell.textContent = site.url;
        }

        // Status

        const statusCell = document.createElement("td");

        statusCell.appendChild(
            createStatus(site.status)
        );

        // HTTP code

        const codeCell = document.createElement("td");

        const code = document.createElement("span");
        code.className = "http-code";

        code.textContent =
            site.status_code ?? "—";

        codeCell.appendChild(code);

        // Last check

        const timeCell = document.createElement("td");
        timeCell.className = "time-cell";

        timeCell.textContent = formatDate(
            site.last_checked
        );

        // Actions

        const actionCell = document.createElement("td");

        actionCell.appendChild(
            createDeleteButton(site)
        );

        row.append(
            urlCell,
            statusCell,
            codeCell,
            timeCell,
            actionCell
        );

        table.appendChild(row);
    }
}


/* API requests */

async function apiRequest(path = "", options = {}) {
    const response = await fetch(
        `${API_URL}${path}`,
        {
            ...options,

            headers: {
                "X-User-ID": USER_ID,
                ...options.headers
            },

            cache: "no-store",
            signal: AbortSignal.timeout(10000)
        }
    );

    if (!response.ok) {
        const data = await response.json()
            .catch(() => ({}));

        const detail =
            typeof data.detail === "string"
                ? data.detail
                : `Ошибка HTTP ${response.status}`;

        throw new Error(detail);
    }

    if (response.status === 204) {
        return null;
    }

    return response.json();
}


async function loadSites() {
    if (loading) {
        pendingRefresh = true;
        return;
    }

    loading = true;
    refreshButton.disabled = true;

    try {
        sites = await apiRequest();

        dataAvailable = true;

        setConnectionStatus(true);

        renderSites();

        lastRefresh.textContent =
            "Обновлено: " +
            new Date().toLocaleTimeString("ru-RU");

    } catch (error) {
        console.error(error);

        dataAvailable = false;

        setConnectionStatus(false);

        renderSites();

        lastRefresh.textContent =
            "Не удалось обновить данные";

    } finally {
        loading = false;
        refreshButton.disabled = false;

        if (pendingRefresh) {
            pendingRefresh = false;
            void loadSites();
        }
    }
}


async function addSite(url) {
    return apiRequest("", {
        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({url})
    });
}


async function deleteSite(siteId) {
    return apiRequest(`/${siteId}`, {
        method: "DELETE"
    });
}


/* Form */

form.addEventListener("submit", async event => {
    event.preventDefault();

    if (adding) {
        return;
    }

    const url = input.value.trim();

    if (!url) {
        showMessage("Введите адрес сайта", "error");
        return;
    }

    adding = true;
    button.disabled = true;
    button.textContent = "Добавление...";

    showMessage("");

    try {
        const site = await addSite(url);

        showMessage(
            `Сайт ${site.url} в списке мониторинга`,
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
        button.textContent = "+ Добавить сайт";
    }
});


/* Filters and refresh */

search.addEventListener("input", renderSites);

filter.addEventListener("change", renderSites);

refreshButton.addEventListener("click", loadSites);

loadSites();

setInterval(
    loadSites,
    REFRESH_INTERVAL
);