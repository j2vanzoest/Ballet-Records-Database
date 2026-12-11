"use strict";

// official sites and logo image sources for the seeded companies
const companyProfiles = {
    "American Ballet Theatre": {
        website: "https://www.abt.org/",
        logo: "https://www.abt.org/wp-content/themes/abt/img/ABT_FullLogo.png",
    },
    "Boston Ballet": {
        website: "https://www.bostonballet.org/",
        logo: "https://www.bostonballet.org/wp-content/themes/boston-ballet/assets/svg/favicon.svg",
    },
    "New York City Ballet": {
        website: "https://www.nycballet.com/",
        logo: "https://d2sg1rrdkabni8.cloudfront.net/releases/2.2.8/images/nycb-logo-2-liner.svg",
    },
    "Pacific Northwest Ballet": {
        website: "https://www.pnb.org/",
        logo: "https://bunny-wp-pullzone-vblyovwx9j.b-cdn.net/wp-content/uploads/2025/09/PNB_Logo_2x.png",
    },
    "San Francisco Ballet": {
        website: "https://www.sfballet.org/",
        logo: "https://www.sfballet.org/app/uploads/2025/06/SFB-LOGO-WHITE-RGB_TM-1.svg",
    },
};

// set up the fields shown in each collection
const resources = [
    {
        key: "ballets",
        label: "Ballets",
        singular: "Ballet",
        description: "Foundational works and their creative origins.",
        idKey: "ballet_id",
        columns: [
            { key: "title", label: "Title" },
            { key: "premiere_year", label: "Premiere" },
            { key: "number_of_acts", label: "Acts" },
            { key: "composer", label: "Composer" },
            { key: "original_choreographer", label: "Choreographer" },
        ],
        fields: [
            { name: "title", label: "Title", required: true, maxLength: 150 },
            {
                name: "premiere_year",
                label: "Premiere year",
                type: "number",
                required: true,
                min: 1500,
                max: 2100,
            },
            {
                name: "number_of_acts",
                label: "Number of acts",
                type: "number",
                required: true,
                min: 1,
                max: 20,
            },
            { name: "composer", label: "Composer", required: true, maxLength: 150 },
            {
                name: "original_choreographer",
                label: "Original choreographer",
                maxLength: 150,
            },
            { name: "synopsis", label: "Synopsis", type: "textarea" },
        ],
    },
    {
        key: "companies",
        label: "Companies",
        singular: "Company",
        description: "Dance companies and their home cities.",
        idKey: "company_id",
        columns: [
            { key: "company_logo", label: "Logo" },
            { key: "company_name", label: "Company" },
            { key: "city", label: "City" },
            { key: "country", label: "Country" },
            { key: "founded_year", label: "Founded" },
            { key: "official_site", label: "Website" },
        ],
        fields: [
            { name: "company_name", label: "Company name", required: true, maxLength: 150 },
            { name: "city", label: "City", required: true, maxLength: 100 },
            { name: "country", label: "Country", required: true, maxLength: 100 },
            {
                name: "founded_year",
                label: "Founded year",
                type: "number",
                min: 1500,
                max: 2100,
            },
        ],
    },
    {
        key: "characters",
        label: "Characters",
        singular: "Character",
        description: "Roles associated with each ballet.",
        idKey: "character_id",
        columns: [
            { key: "ballet_title", label: "Ballet" },
            { key: "character_name", label: "Character" },
            { key: "role_type", label: "Role type" },
            { key: "description", label: "Description" },
        ],
        fields: [
            {
                name: "ballet_id",
                label: "Ballet",
                type: "select",
                required: true,
                optionsUrl: "/api/ballets",
                optionId: "ballet_id",
                optionLabel: (record) => record.title,
            },
            {
                name: "character_name",
                label: "Character name",
                required: true,
                maxLength: 150,
            },
            {
                name: "role_type",
                label: "Role type",
                type: "select",
                required: true,
                options: ["Principal", "Supporting", "Ensemble"],
            },
            { name: "description", label: "Description", type: "textarea" },
        ],
    },
    {
        key: "dancers",
        label: "Dancers",
        singular: "Dancer",
        description: "Performers and their ranks within a company.",
        idKey: "dancer_id",
        columns: [
            { key: "full_name", label: "Dancer" },
            { key: "company_name", label: "Company" },
            { key: "dancer_rank", label: "Rank" },
        ],
        fields: [
            {
                name: "company_id",
                label: "Company",
                type: "select",
                required: true,
                optionsUrl: "/api/companies",
                optionId: "company_id",
                optionLabel: (record) => record.company_name,
            },
            { name: "first_name", label: "First name", required: true, maxLength: 100 },
            { name: "last_name", label: "Last name", required: true, maxLength: 100 },
            {
                name: "dancer_rank",
                label: "Dancer rank",
                type: "select",
                required: true,
                options: [
                    "Principal",
                    "Soloist",
                    "Corps de Ballet",
                    "Apprentice",
                ],
            },
        ],
    },
    {
        key: "productions",
        label: "Productions",
        singular: "Production",
        description: "Staged works, companies, venues, and dates.",
        idKey: "production_id",
        columns: [
            { key: "production_name", label: "Production" },
            { key: "ballet_title", label: "Ballet" },
            { key: "company_name", label: "Company" },
            { key: "venue", label: "Venue" },
            {
                key: "date_range",
                label: "Dates",
                value: (record) => `${record.start_date} – ${record.end_date}`,
            },
        ],
        fields: [
            {
                name: "ballet_id",
                label: "Ballet",
                type: "select",
                required: true,
                optionsUrl: "/api/ballets",
                optionId: "ballet_id",
                optionLabel: (record) => record.title,
            },
            {
                name: "company_id",
                label: "Company",
                type: "select",
                required: true,
                optionsUrl: "/api/companies",
                optionId: "company_id",
                optionLabel: (record) => record.company_name,
            },
            {
                name: "production_name",
                label: "Production name",
                required: true,
                maxLength: 150,
            },
            { name: "venue", label: "Venue", required: true, maxLength: 150 },
            { name: "start_date", label: "Start date", type: "date", required: true },
            { name: "end_date", label: "End date", type: "date", required: true },
        ],
    },
    {
        key: "performances",
        label: "Performance dates",
        singular: "Performance date",
        description: "Schedule dates, cast every role, then finalize each date.",
        idKey: "performance_id",
        columns: [
            { key: "production_name", label: "Production" },
            { key: "performance_date", label: "Date" },
            {
                key: "role_coverage",
                label: "Primary roles",
                value: (record) => `${record.primary_count} / ${record.role_count}`,
            },
            { key: "status", label: "Status" },
        ],
        fields: [
            {
                name: "production_id",
                label: "Production",
                type: "select",
                required: true,
                optionsUrl: "/api/productions",
                optionId: "production_id",
                optionLabel: (record) => record.production_name,
                optionData: {
                    startDate: "start_date",
                    endDate: "end_date",
                },
            },
            {
                name: "performance_date",
                label: "Performance date",
                type: "date",
                required: true,
            },
        ],
    },
    {
        key: "castings",
        label: "Casting",
        singular: "Casting assignment",
        description: "Assign a Primary to every role; add up to two Alternates and Understudies.",
        idKey: "casting_id",
        columns: [
            { key: "production_name", label: "Production" },
            {
                key: "character_name",
                label: "Character",
                value: (record) => `${record.character_name} · ${record.ballet_title}`,
            },
            {
                key: "dancer_name",
                label: "Dancer",
                value: (record) => `${record.first_name} ${record.last_name}`,
            },
            { key: "performance_date", label: "Performance date" },
            { key: "cast_type", label: "Cast type" },
        ],
        fields: [
            {
                name: "production_id",
                label: "Production",
                type: "select",
                required: true,
                optionsUrl: "/api/productions",
                optionId: "production_id",
                optionLabel: (record) =>
                    `${record.production_name} · ${record.ballet_title} (${record.start_date}–${record.end_date})`,
                optionData: {
                    balletId: "ballet_id",
                    companyId: "company_id",
                    startDate: "start_date",
                    endDate: "end_date",
                },
            },
            {
                name: "character_id",
                label: "Character",
                type: "select",
                required: true,
                optionsUrl: "/api/characters",
                optionId: "character_id",
                optionLabel: (record) => `${record.character_name} · ${record.ballet_title}`,
                optionData: { balletId: "ballet_id" },
            },
            {
                name: "dancer_id",
                label: "Dancer",
                type: "select",
                required: true,
                optionsUrl: "/api/dancers",
                optionId: "dancer_id",
                optionLabel: (record) =>
                    `${record.first_name} ${record.last_name} · ${record.company_name}`,
                optionData: { companyId: "company_id" },
            },
            {
                name: "performance_date",
                label: "Performance date",
                type: "select",
                required: true,
                optionsUrl: "/api/performances",
                optionId: "performance_date",
                optionLabel: (record) =>
                    `${record.performance_date} · ${record.status}`,
                optionData: { productionId: "production_id" },
            },
            {
                name: "cast_type",
                label: "Cast type",
                type: "select",
                required: true,
                options: ["Primary", "Alternate", "Understudy"],
            },
        ],
    },
];

// connect the page elements to this script
const message = document.querySelector("#message");
const entityTabs = document.querySelector("#entity-tabs");
const entityKicker = document.querySelector("#entity-kicker");
const entityTitle = document.querySelector("#entity-title");
const entityDescription = document.querySelector("#entity-description");
const recordCount = document.querySelector("#record-count");
const editModeButton = document.querySelector("#edit-mode-button");
const createButton = document.querySelector("#create-button");
const refreshButton = document.querySelector("#refresh-button");
const recordSearch = document.querySelector("#record-search");
const tableHeadRow = document.querySelector("#table-head-row");
const recordTableBody = document.querySelector("#record-table-body");
const recordDialog = document.querySelector("#record-dialog");
const recordForm = document.querySelector("#record-form");
const dialogTitle = document.querySelector("#dialog-title");
const formFields = document.querySelector("#form-fields");
const cancelDialog = document.querySelector("#cancel-dialog");
const closeDialog = document.querySelector("#close-dialog");

let activeResource = resources[0];
let records = [];
let editingRecord = null;
let editMode = false;

// send a request to the server and return its json response
async function requestJson(url, options = {}) {
    const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        const details = data.errors?.join(" ") || data.error;
        throw new Error(details || "The request could not be completed.");
    }

    return data;
}

function showMessage(text, isError = true) {
    message.textContent = text;
    message.classList.toggle("message-error", isError);
    message.classList.toggle("message-success", !isError);
    message.classList.remove("hidden");
}

function clearMessage() {
    message.textContent = "";
    message.classList.add("hidden");
}

function createTextCell(value) {
    const cell = document.createElement("td");
    // treat database values as text rather than executable markup
    cell.textContent = value === null || value === undefined || value === ""
        ? "—"
        : String(value);
    return cell;
}

function createCompanyCell(record, column) {
    const cell = document.createElement("td");
    const profile = companyProfiles[record.company_name];
    if (!profile) {
        if (column.key === "company_logo" || column.key === "official_site") {
            cell.textContent = "—";
            return cell;
        }
        return createTextCell(record[column.key]);
    }

    if (column.key === "company_logo") {
        const link = document.createElement("a");
        link.className = "company-logo-link";
        link.href = profile.website;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.setAttribute("aria-label", `Visit ${record.company_name} website`);

        const image = document.createElement("img");
        image.className = "company-logo";
        image.src = profile.logo;
        image.alt = `${record.company_name} logo`;
        image.loading = "lazy";
        image.addEventListener("error", () => {
            const fallback = document.createElement("span");
            fallback.className = "company-logo-fallback";
            fallback.textContent = record.company_name
                .split(" ")
                .map((word) => word[0])
                .join("")
                .slice(0, 3);
            image.replaceWith(fallback);
        }, { once: true });
        link.append(image);
        cell.append(link);
        return cell;
    }

    if (column.key === "official_site") {
        const link = document.createElement("a");
        link.className = "company-website";
        link.href = profile.website;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = "Visit website";
        link.setAttribute("aria-label", `Visit ${record.company_name} website`);
        cell.append(link);
        return cell;
    }

    return createTextCell(record[column.key]);
}

function makeActionButton(label, className, handler) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = className;
    button.textContent = label;
    button.addEventListener("click", handler);
    return button;
}

function renderTabs() {
    entityTabs.replaceChildren();
    for (const resource of resources) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "entity-tab";
        button.role = "tab";
        button.textContent = resource.label;
        button.setAttribute("aria-selected", String(resource.key === activeResource.key));
        button.addEventListener("click", () => selectResource(resource));
        entityTabs.append(button);
    }
}

// show the records for the selected collection
function renderRecords() {
    entityKicker.textContent = "Collection";
    entityTitle.textContent = activeResource.label;
    entityDescription.textContent = activeResource.description;
    createButton.classList.toggle("hidden", !editMode);
    tableHeadRow.replaceChildren();
    for (const column of activeResource.columns) {
        const heading = document.createElement("th");
        heading.scope = "col";
        heading.textContent = column.label;
        tableHeadRow.append(heading);
    }
    if (editMode) {
        const actionsHeading = document.createElement("th");
        actionsHeading.scope = "col";
        actionsHeading.textContent = "Actions";
        tableHeadRow.append(actionsHeading);
    }

    const searchTerm = recordSearch.value.trim().toLocaleLowerCase();
    const visibleRecords = records.filter((record) =>
        Object.values(record).some((value) =>
            String(value ?? "").toLocaleLowerCase().includes(searchTerm)
        )
    );
    recordCount.textContent = `${visibleRecords.length} ${
        visibleRecords.length === 1 ? "record" : "records"
    }`;
    recordTableBody.replaceChildren();

    if (visibleRecords.length === 0) {
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.colSpan = activeResource.columns.length + Number(editMode);
        cell.className = "empty-state";
        cell.textContent = records.length
            ? "No records match this search."
            : "No records in this collection yet.";
        row.append(cell);
        recordTableBody.append(row);
        return;
    }

    for (const record of visibleRecords) {
        const row = document.createElement("tr");
        for (const column of activeResource.columns) {
            let value = column.value
                ? column.value(record)
                : record[column.key];
            if (column.key === "full_name") {
                value = `${record.first_name} ${record.last_name}`;
            }
            row.append(
                activeResource.key === "companies"
                    ? createCompanyCell(record, column)
                    : createTextCell(value)
            );
        }

        if (editMode) {
            const actions = document.createElement("td");
            actions.className = "row-actions";
            if (activeResource.key === "performances") {
                actions.append(makeActionButton(
                    record.status === "finalized" ? "Reopen" : "Finalize",
                    "text-button",
                    () => changePerformanceStatus(record),
                ));
            }
            const editButton = makeActionButton(
                "Edit",
                "text-button",
                () => openEditor(record),
            );
            const deleteButton = makeActionButton(
                "Delete",
                "text-button text-button-danger",
                () => deleteRecord(record),
            );
            if (
                activeResource.key === "performances"
                && record.status === "finalized"
            ) {
                editButton.disabled = true;
                deleteButton.disabled = true;
            }
            actions.append(editButton, deleteButton);
            row.append(actions);
        }
        recordTableBody.append(row);
    }
}

async function loadRecords() {
    refreshButton.disabled = true;
    recordCount.textContent = "Loading…";
    try {
        records = await requestJson(`/api/${activeResource.key}`);
        renderRecords();
        clearMessage();
    } catch (error) {
        records = [];
        renderRecords();
        recordCount.textContent = "Unavailable";
        showMessage(`Unable to load ${activeResource.label.toLowerCase()}: ${error.message}`);
    } finally {
        refreshButton.disabled = false;
    }
}

async function selectResource(resource) {
    activeResource = resource;
    editMode = false;
    editModeButton.setAttribute("aria-pressed", "false");
    editModeButton.textContent = "Edit records";
    recordSearch.value = "";
    renderTabs();
    renderRecords();
    await loadRecords();
}

// build the fields used by the add and edit forms
function makeInput(field) {
    const control = field.type === "textarea"
        ? document.createElement("textarea")
        : document.createElement(field.type === "select" ? "select" : "input");

    if (field.type !== "textarea" && field.type !== "select") {
        control.type = field.type || "text";
    }
    control.id = `field-${field.name}`;
    control.name = field.name;
    control.required = Boolean(field.required);
    if (field.maxLength) {
        control.maxLength = field.maxLength;
    }
    if (field.min !== undefined) {
        control.min = field.min;
    }
    if (field.max !== undefined) {
        control.max = field.max;
    }
    return control;
}

async function addSelectOptions(control, field, currentValue) {
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "Choose an option";
    control.append(placeholder);

    const options = field.optionsUrl
        ? await requestJson(field.optionsUrl)
        : field.options.map((label) => ({ label }));

    for (const option of options) {
        const item = document.createElement("option");
        item.value = field.optionsUrl ? option[field.optionId] : option.label;
        item.textContent = field.optionsUrl
            ? field.optionLabel(option)
            : option.label;
        for (const [dataName, recordKey] of Object.entries(field.optionData || {})) {
            item.dataset[dataName] = option[recordKey];
        }
        control.append(item);
    }
    if (currentValue !== undefined && currentValue !== null) {
        control.value = String(currentValue);
    }
}

// limit casting choices to the selected production
function configureCastingFields() {
    if (activeResource.key !== "castings") {
        return;
    }

    const productionSelect = recordForm.elements.namedItem("production_id");
    const characterSelect = recordForm.elements.namedItem("character_id");
    const dancerSelect = recordForm.elements.namedItem("dancer_id");
    const performanceDate = recordForm.elements.namedItem("performance_date");
    const allCharacterOptions = Array.from(characterSelect.options)
        .map((option) => option.cloneNode(true));
    const allDancerOptions = Array.from(dancerSelect.options)
        .map((option) => option.cloneNode(true));
    const allPerformanceOptions = Array.from(performanceDate.options)
        .map((option) => option.cloneNode(true));

    const updateCastingChoices = () => {
        const production = productionSelect.selectedOptions[0];
        const previousCharacter = characterSelect.value;
        const characterOptions = allCharacterOptions.filter((option) =>
            option.value === ""
            || (
                production?.value
                && option.dataset.balletId === production.dataset.balletId
            )
        );
        characterSelect.replaceChildren(...characterOptions);
        characterSelect.disabled = !production?.value;
        characterSelect.value = characterOptions.some(
            (option) => option.value === previousCharacter,
        ) ? previousCharacter : "";

        const previousDancer = dancerSelect.value;
        const dancerOptions = allDancerOptions.filter((option) =>
            option.value === ""
            || (
                production?.value
                && option.dataset.companyId === production.dataset.companyId
            )
        );
        dancerSelect.replaceChildren(...dancerOptions);
        dancerSelect.disabled = !production?.value;
        dancerSelect.value = dancerOptions.some(
            (option) => option.value === previousDancer,
        ) ? previousDancer : "";

        const previousDate = performanceDate.value;
        const dateOptions = allPerformanceOptions.filter((option) =>
            option.value === ""
            || (
                production?.value
                && option.dataset.productionId === production.value
            )
        );
        performanceDate.replaceChildren(...dateOptions);
        performanceDate.disabled = !production?.value;
        performanceDate.value = dateOptions.some(
            (option) => option.value === previousDate,
        ) ? previousDate : "";
        if (production?.value && dateOptions.length === 1) {
            dateOptions[0].textContent = "No performance dates scheduled";
        }
    };

    productionSelect.addEventListener("change", updateCastingChoices);
    updateCastingChoices();
}

function configurePerformanceDateField() {
    if (activeResource.key !== "performances") {
        return;
    }

    const productionSelect = recordForm.elements.namedItem("production_id");
    const performanceDate = recordForm.elements.namedItem("performance_date");
    const updateDateLimits = () => {
        const production = productionSelect.selectedOptions[0];
        performanceDate.min = production?.dataset.startDate || "";
        performanceDate.max = production?.dataset.endDate || "";
    };

    productionSelect.addEventListener("change", updateDateLimits);
    updateDateLimits();
}

async function openEditor(record = null) {
    editingRecord = record;
    recordForm.reset();
    formFields.replaceChildren();
    dialogTitle.textContent = record
        ? `Edit ${activeResource.singular.toLowerCase()}`
        : `Add ${activeResource.singular.toLowerCase()}`;

    try {
        for (const field of activeResource.fields) {
            const wrapper = document.createElement("div");
            wrapper.className = "form-field";
            const label = document.createElement("label");
            label.htmlFor = `field-${field.name}`;
            label.textContent = field.label;
            const control = makeInput(field);

            if (field.type === "select") {
                await addSelectOptions(control, field, record?.[field.name]);
            } else if (record && record[field.name] !== null) {
                control.value = record[field.name] ?? "";
            }
            if (
                activeResource.key === "performances"
                && field.name === "production_id"
                && record
            ) {
                control.disabled = true;
            }

            wrapper.append(label, control);
            formFields.append(wrapper);
        }
        configureCastingFields();
        configurePerformanceDateField();
        recordDialog.showModal();
    } catch (error) {
        showMessage(`Unable to load editor options: ${error.message}`);
    }
}

// save a new record or update the one being edited
async function saveRecord(event) {
    event.preventDefault();
    const payload = {};
    const formData = new FormData(recordForm);
    for (const field of activeResource.fields) {
        const control = recordForm.elements.namedItem(field.name);
        const value = control.disabled && editingRecord
            ? editingRecord[field.name]
            : formData.get(field.name);
        payload[field.name] = field.type === "number"
            ? (value === "" ? null : Number(value))
            : value;
    }

    const url = editingRecord
        ? `/api/${activeResource.key}/${editingRecord[activeResource.idKey]}`
        : `/api/${activeResource.key}`;
    try {
        const result = await requestJson(url, {
            method: editingRecord ? "PUT" : "POST",
            body: JSON.stringify(payload),
        });
        recordDialog.close();
        await loadRecords();
        showMessage(result.message || "Record saved.", false);
    } catch (error) {
        showMessage(`Unable to save record: ${error.message}`);
    }
}

// finalize a complete date or reopen it for changes
async function changePerformanceStatus(performance) {
    const action = performance.status === "finalized" ? "reopen" : "finalize";
    try {
        const result = await requestJson(
            `/api/performances/${performance.performance_id}/${action}`,
            { method: "POST" },
        );
        await loadRecords();
        showMessage(result.message, false);
    } catch (error) {
        showMessage(`Unable to ${action} performance date: ${error.message}`);
    }
}

// ask before removing a record
async function deleteRecord(record) {
    const labelColumn = activeResource.columns[0];
    const label = labelColumn.value
        ? labelColumn.value(record)
        : record[labelColumn.key];
    const confirmation = activeResource.key === "performances"
        ? `Delete ${label} on ${record.performance_date}? Its casting assignments will also be deleted.`
        : `Delete “${label}”? This cannot be undone.`;
    if (!window.confirm(confirmation)) {
        return;
    }

    try {
        const result = await requestJson(
            `/api/${activeResource.key}/${record[activeResource.idKey]}`,
            { method: "DELETE" },
        );
        await loadRecords();
        showMessage(result.message || "Record deleted.", false);
    } catch (error) {
        showMessage(`Unable to delete record: ${error.message}`);
    }
}

editModeButton.addEventListener("click", () => {
    editMode = !editMode;
    editModeButton.setAttribute("aria-pressed", String(editMode));
    editModeButton.textContent = editMode ? "Done editing" : "Edit records";
    renderRecords();
});
createButton.addEventListener("click", () => openEditor());
refreshButton.addEventListener("click", loadRecords);
recordSearch.addEventListener("input", renderRecords);
recordForm.addEventListener("submit", saveRecord);
cancelDialog.addEventListener("click", () => recordDialog.close());
closeDialog.addEventListener("click", () => recordDialog.close());

// load the first collection
async function initialize() {
    renderTabs();
    renderRecords();
    await loadRecords();
}

initialize();
