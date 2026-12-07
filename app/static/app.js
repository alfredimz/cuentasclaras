/*
 * CuentasClaras: lógica de la interfaz.
 *
 * Conecta la página con la API: roomies, gastos, saldos, pagos y resumen.
 * JavaScript nativo, sin librerías.
 *
 * Reglas que cumple todo el archivo:
 * - Nada que escriba el usuario o devuelva la API se inserta como HTML: los
 *   textos entran con textContent y los elementos se crean nodo a nodo.
 * - El dinero viaja siempre como entero de centavos. La conversión entre pesos
 *   y centavos se hace con texto y aritmética de enteros, nunca con decimales.
 * - Una sola fuente de datos: las partes, los saldos, los pagos sugeridos y los
 *   totales se muestran tal como los entrega la API; aquí no se calculan.
 * - Todo error termina en un aviso visible.
 */
"use strict";

(function () {
  const API_BASE = "/api/v1";
  const REQUEST_TIMEOUT_MS = 10000;
  const HEALTH_TIMEOUT_MS = 4000;
  const HEALTH_INTERVAL_MS = 5000;
  const SUCCESS_TOAST_MS = 5000;
  const MAX_TOASTS = 3;
  const MAX_PESO_DIGITS = 6;

  const CONNECTION_MESSAGE =
    "No se pudo conectar con el servidor. Comprueba que CuentasClaras sigue en marcha y vuelve a intentarlo.";
  const LOADING_TEXT = "Cargando…";
  const SAVED_NOT_REFRESHED_MESSAGE =
    "Se guardó, pero no se pudo actualizar la página. Pulsa «Reintentar ahora» o espera unos segundos.";

  // Problemas que impiden tener los datos al día y cómo se explica cada uno.
  const PROBLEMS = {
    offline: {
      title: "Sin conexión con el servidor.",
      detail:
        "Lo que ves puede no estar al día y los cambios no se guardarán. Se vuelve a intentar cada pocos segundos.",
      placeholder: "Sin conexión: los datos aparecerán cuando el servidor vuelva a responder.",
      recovered: "Se recuperó la conexión y los datos están al día.",
    },
    server: {
      title: "El servidor respondió con un error.",
      detail: "Lo que ves puede no estar al día. Se vuelve a intentar cada pocos segundos.",
      placeholder:
        "No se pudieron cargar los datos: el servidor respondió con un error. Se vuelve a intentar cada pocos segundos.",
      recovered: "La página volvió a actualizarse y los datos están al día.",
    },
  };

  const CATEGORY_LABELS = {
    renta: "Renta",
    servicios: "Servicios",
    despensa: "Despensa",
    limpieza: "Limpieza",
    otros: "Otros",
  };

  const MONTH_NAMES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

  const SECTIONS = ["balances", "summary", "roommates", "expenses", "payments"];

  // Campo de la API -> identificador del control que lo representa en la página.
  const ROOMMATE_FIELDS = { name: "roommate-name" };
  const EXPENSE_FIELDS = {
    description: "expense-description",
    amount_cents: "expense-amount",
    date: "expense-date",
    category: "expense-category",
    paid_by_id: "expense-paid-by",
    participant_ids: "expense-participants",
  };
  const FILTER_FIELDS = {
    category: "filter-category",
    paid_by_id: "filter-paid-by",
    participant_id: "filter-participant",
    date_from: "filter-date-from",
    date_to: "filter-date-to",
  };
  const PAYMENT_FIELDS = {
    from_roommate_id: "payment-from",
    to_roommate_id: "payment-to",
    amount_cents: "payment-amount",
    date: "payment-date",
  };

  const state = {
    roommates: [],
    expenses: [],
    payments: [],
    balances: [],
    suggestedPayments: [],
    summary: null,
    filters: {},
    // Hay datos de la API en pantalla.
    loaded: false,
    // Problema vigente: null, "offline" (el servidor no responde) o "server"
    // (responde, pero con un error).
    problem: null,
    // Hay una consulta del estado del servidor en curso.
    checkingConnection: false,
    // Acción abierta dentro de una fila: { kind, id, mode }. Solo una a la vez.
    rowAction: null,
    // Gasto que se está editando en el formulario, tal como lo entregó la API.
    editingExpense: null,
  };

  const byId = (id) => document.getElementById(id);

  const elements = {
    toastRegion: byId("toast-region"),
    connectionBanner: byId("connection-banner"),
    bannerTitle: byId("connection-banner-title"),
    bannerDetail: byId("connection-banner-detail"),
    connectionRetry: byId("connection-retry-button"),
    balanceList: byId("balance-list"),
    balanceEmpty: byId("balance-empty"),
    suggestionTitle: byId("sugeridos-titulo"),
    suggestionList: byId("suggested-payment-list"),
    balancesSettled: byId("balances-settled"),
    summaryTotal: byId("summary-total"),
    summaryRows: byId("summary-rows"),
    roommateForm: byId("roommate-form"),
    roommateName: byId("roommate-name"),
    roommateAddButton: byId("roommate-add-button"),
    roommateList: byId("roommate-list"),
    roommateEmpty: byId("roommate-empty"),
    expenseForm: byId("expense-form"),
    expenseFormTitle: byId("gasto-form-titulo"),
    expenseDescription: byId("expense-description"),
    expenseAmount: byId("expense-amount"),
    expenseDate: byId("expense-date"),
    expenseCategory: byId("expense-category"),
    expensePaidBy: byId("expense-paid-by"),
    expenseParticipants: byId("expense-participants-options"),
    expenseNoRoommates: byId("expense-no-roommates"),
    expenseSubmit: byId("expense-submit-button"),
    expenseCancelEdit: byId("expense-cancel-edit-button"),
    filterForm: byId("expense-filter-form"),
    filterCategory: byId("filter-category"),
    filterPaidBy: byId("filter-paid-by"),
    filterParticipant: byId("filter-participant"),
    filterDateFrom: byId("filter-date-from"),
    filterDateTo: byId("filter-date-to"),
    filterApply: byId("filter-apply-button"),
    filterClear: byId("filter-clear-button"),
    expenseListTitle: byId("lista-gastos-titulo"),
    expenseList: byId("expense-list"),
    expenseEmpty: byId("expense-empty"),
    paymentForm: byId("payment-form"),
    paymentFrom: byId("payment-from"),
    paymentTo: byId("payment-to"),
    paymentAmount: byId("payment-amount"),
    paymentDate: byId("payment-date"),
    paymentNoRoommates: byId("payment-no-roommates"),
    paymentSubmit: byId("payment-submit-button"),
    paymentListTitle: byId("lista-pagos-titulo"),
    paymentList: byId("payment-list"),
    paymentEmpty: byId("payment-empty"),
  };

  // --- Comunicación con la API -------------------------------------------

  class ApiError extends Error {
    constructor(message, status, code, details) {
      super(message);
      this.status = status;
      this.code = code;
      this.details = details;
    }
  }

  class ConnectionError extends Error {}

  async function request(method, path, body, timeoutMs) {
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), timeoutMs || REQUEST_TIMEOUT_MS);
    const options = { method, signal: controller.signal };
    if (body !== undefined && body !== null) {
      options.headers = { "Content-Type": "application/json" };
      options.body = JSON.stringify(body);
    }

    let response;
    try {
      response = await fetch(API_BASE + path, options);
    } catch (error) {
      throw new ConnectionError(CONNECTION_MESSAGE);
    } finally {
      window.clearTimeout(timer);
    }

    if (response.status === 204) {
      return null;
    }
    let data = null;
    try {
      data = await response.json();
    } catch (error) {
      data = null;
    }
    if (!response.ok) {
      const apiError = data !== null && typeof data === "object" ? data.error : null;
      if (apiError && typeof apiError.message === "string") {
        throw new ApiError(
          apiError.message,
          response.status,
          typeof apiError.code === "string" ? apiError.code : "",
          Array.isArray(apiError.details) ? apiError.details : []
        );
      }
      throw new ApiError(`El servidor respondió con un error (${response.status}).`, response.status, "", []);
    }
    return data;
  }

  // --- Dinero y fechas ---------------------------------------------------

  /*
   * Convierte a centavos enteros un monto escrito en pesos.
   * Acepta dígitos con punto decimal opcional y uno o dos decimales; tolera el
   * signo «$», los espacios y las comas de miles bien colocadas.
   * Devuelve { cents } o { message } con la explicación del rechazo.
   */
  function parsePesos(text) {
    const cleaned = text.replace(/\s+/g, "").replace(/^\$/, "");
    if (cleaned === "") {
      return { message: "Escribe el monto en pesos." };
    }
    const match = /^(\d+|\d{1,3}(?:,\d{3})+)(?:\.(\d{1,2}))?$/.exec(cleaned);
    if (match === null) {
      return {
        message:
          "Escribe el monto con punto decimal y dos decimales como máximo, por ejemplo 1,234.50.",
      };
    }
    const pesoDigits = match[1].replace(/,/g, "").replace(/^0+(?=\d)/, "");
    if (pesoDigits.length > MAX_PESO_DIGITS) {
      return { message: "El monto máximo es $999,999.99." };
    }
    const centDigits = (match[2] === undefined ? "" : match[2]).padEnd(2, "0");
    const cents = Number.parseInt(pesoDigits, 10) * 100 + Number.parseInt(centDigits, 10);
    if (cents < 1) {
      return { message: "El monto debe ser mayor que cero." };
    }
    return { cents };
  }

  function splitCents(cents) {
    const absolute = Math.abs(cents);
    return {
      pesos: String(Math.trunc(absolute / 100)),
      cents: String(absolute % 100).padStart(2, "0"),
    };
  }

  // 123450 -> «$1,234.50». El signo no se escribe: lo expresa el texto que acompaña.
  function formatMoney(cents) {
    const parts = splitCents(cents);
    const grouped = parts.pesos.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    return `$${grouped}.${parts.cents}`;
  }

  // 123450 -> «1234.50», para volver a escribirlo en el formulario
  function centsToInputText(cents) {
    const parts = splitCents(cents);
    return `${parts.pesos}.${parts.cents}`;
  }

  function todayIso() {
    const now = new Date();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${now.getFullYear()}-${month}-${day}`;
  }

  // «2026-12-06» -> «6 dic 2026», sin pasar por conversiones de zona horaria
  function formatDate(isoDate) {
    const parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(isoDate);
    if (parts === null) {
      return isoDate;
    }
    const month = MONTH_NAMES[Number.parseInt(parts[2], 10) - 1];
    return `${Number.parseInt(parts[3], 10)} ${month} ${parts[1]}`;
  }

  // --- Construcción de nodos ---------------------------------------------

  function createElement(tag, options, children) {
    const node = document.createElement(tag);
    const settings = options || {};
    if (settings.className) {
      node.className = settings.className;
    }
    if (settings.text !== undefined) {
      node.textContent = settings.text;
    }
    if (settings.testId) {
      node.dataset.testid = settings.testId;
    }
    for (const [name, value] of Object.entries(settings.attributes || {})) {
      node.setAttribute(name, value);
    }
    for (const child of children || []) {
      node.append(child);
    }
    return node;
  }

  // Botón con un texto adicional, oculto a la vista, para lectores de pantalla.
  function createButton(label, hiddenLabel, className, testId, type) {
    const button = createElement("button", {
      className: `button ${className}`,
      testId,
      attributes: { type: type || "button" },
    });
    button.append(label);
    if (hiddenLabel) {
      button.append(createElement("span", { className: "visually-hidden", text: ` ${hiddenLabel}` }));
    }
    return button;
  }

  function focusByTestId(testId) {
    const target = document.querySelector(`[data-testid="${testId}"]`);
    if (target !== null) {
      target.focus();
    }
  }

  // --- Avisos ------------------------------------------------------------

  const TOAST_KINDS = {
    // Los avisos de éxito e informativos los anuncia la zona de avisos, que es
    // una región viva; los de error llevan además su propio papel de alerta.
    success: { className: "toast-success", role: null, prefix: "Listo.", persistent: false },
    info: { className: "toast-info", role: null, prefix: "Aviso.", persistent: false },
    error: { className: "toast-error", role: "alert", prefix: "No se pudo completar.", persistent: true },
    // Algo salió bien a medias: se ve como un error y tampoco se cierra solo.
    warning: { className: "toast-error", role: "alert", prefix: "Atención.", persistent: true },
  };

  function showToast(kind, text) {
    const settings = TOAST_KINDS[kind];
    const message = createElement("p", { className: "toast-text" }, [
      createElement("strong", { text: settings.prefix }),
      ` ${text}`,
    ]);
    const closeButton = createElement("button", {
      className: "toast-close",
      text: "Cerrar",
      testId: "toast-close-button",
      attributes: { type: "button", "aria-label": "Cerrar aviso" },
    });
    const toast = createElement(
      "div",
      {
        className: `toast ${settings.className}`,
        testId: `toast-${kind}`,
        attributes: settings.role === null ? {} : { role: settings.role },
      },
      [message, closeButton]
    );
    closeButton.addEventListener("click", () => toast.remove());

    // Un aviso idéntico a otro que sigue a la vista lo sustituye, no lo duplica.
    for (const existing of elements.toastRegion.querySelectorAll(`.${settings.className}`)) {
      if (existing.querySelector(".toast-text").textContent === message.textContent) {
        existing.remove();
      }
    }
    elements.toastRegion.append(toast);
    // Como máximo hay MAX_TOASTS avisos a la vez: al llegar uno más, se cierra el más antiguo.
    while (elements.toastRegion.children.length > MAX_TOASTS) {
      elements.toastRegion.firstElementChild.remove();
    }
    if (!settings.persistent) {
      window.setTimeout(() => toast.remove(), SUCCESS_TOAST_MS);
    }
  }

  // Cierra todos los avisos a la vista. Devuelve true si había alguno.
  function dismissToasts() {
    const hadToasts = elements.toastRegion.children.length > 0;
    elements.toastRegion.replaceChildren();
    return hadToasts;
  }

  // --- Errores junto a los campos ----------------------------------------

  function showFieldError(controlId, message) {
    const control = byId(controlId);
    const errorNode = byId(`${controlId}-error`);
    if (control === null || errorNode === null) {
      return;
    }
    errorNode.textContent = message;
    errorNode.hidden = false;
    // aria-invalid solo es válido en campos; un grupo de casillas no lo admite.
    if (control.tagName !== "FIELDSET") {
      control.setAttribute("aria-invalid", "true");
    }
    const field = control.closest(".field, .choice-group");
    if (field !== null) {
      field.classList.add("field-invalid");
    }
  }

  function clearFieldErrors(fieldMap) {
    for (const controlId of Object.values(fieldMap)) {
      const control = byId(controlId);
      const errorNode = byId(`${controlId}-error`);
      if (control === null || errorNode === null) {
        continue;
      }
      errorNode.textContent = "";
      errorNode.hidden = true;
      control.removeAttribute("aria-invalid");
      const field = control.closest(".field, .choice-group");
      if (field !== null) {
        field.classList.remove("field-invalid");
      }
    }
  }

  /*
   * Muestra un error: siempre en un aviso y, si la API indica campos, también
   * junto a cada campo. El texto es el que devuelve la API. Si el fallo es de
   * conexión, además se muestra el aviso fijo de sin conexión.
   */
  function reportError(error, fieldMap) {
    let text = error instanceof ApiError || error instanceof ConnectionError
      ? error.message
      : "Ocurrió un error inesperado en la página. Recárgala y vuelve a intentarlo.";
    if (error instanceof ConnectionError) {
      setProblem("offline");
    }
    if (error instanceof ApiError) {
      const extra = [];
      for (const detail of error.details) {
        const fieldName = String(detail.field).split(".")[0];
        const controlId = fieldMap ? fieldMap[fieldName] : undefined;
        if (controlId) {
          showFieldError(controlId, detail.message);
        }
        if (detail.message !== error.message && !extra.includes(detail.message)) {
          extra.push(detail.message);
        }
      }
      if (extra.length > 0) {
        text = `${text} ${extra.join(" ")}`;
      }
    }
    showToast("error", text);
  }

  /*
   * Lee un campo de monto. Si su formato no es válido, muestra el motivo junto
   * al campo y en un aviso, y devuelve null.
   */
  function readAmount(input, controlId) {
    const amount = parsePesos(input.value);
    if (amount.message !== undefined) {
      showFieldError(controlId, amount.message);
      showToast("error", amount.message);
      input.focus();
      return null;
    }
    return amount.cents;
  }

  // Los formularios que necesitan roomies no se pueden enviar si no los hay.
  function applyFormAvailability() {
    const count = state.roommates.length;
    elements.expenseSubmit.disabled = count < 1;
    elements.expenseNoRoommates.hidden = count >= 1;
    elements.paymentSubmit.disabled = count < 2;
    elements.paymentNoRoommates.hidden = count >= 2;
  }

  /*
   * Ejecuta una acción con su botón deshabilitado mientras dura. Si el botón ya
   * está ocupado o deshabilitado, no hace nada: así un doble Intro no envía dos
   * peticiones. Al terminar devuelve el foco al botón si se perdió por haberlo
   * deshabilitado.
   */
  async function withBusyButton(button, action) {
    if (button.disabled) {
      return undefined;
    }
    const hadFocus = document.activeElement === button;
    button.disabled = true;
    try {
      return await action();
    } finally {
      button.disabled = false;
      applyFormAvailability();
      if (hadFocus && document.activeElement === document.body && button.isConnected && !button.disabled) {
        button.focus();
      }
    }
  }

  // --- Carga de datos y estado de la conexión ----------------------------

  // Muestra en cada sección el texto de espera, u oculta la espera y enseña los datos.
  function setPlaceholders(text) {
    for (const section of SECTIONS) {
      const placeholder = byId(`${section}-placeholder`);
      const content = byId(`${section}-content`);
      placeholder.textContent = text === null ? "" : text;
      placeholder.hidden = text === null;
      content.hidden = text !== null;
    }
  }

  // Tipo de problema que revela un fallo: sin respuesta, o respuesta con error.
  function problemOf(error) {
    return error instanceof ConnectionError ? "offline" : "server";
  }

  /*
   * Muestra u oculta el aviso fijo. ``kind`` es null (sin problema), "offline"
   * o "server". Si todavía no hay datos en pantalla, cada sección lo explica.
   */
  function setProblem(kind) {
    state.problem = kind;
    elements.connectionBanner.hidden = kind === null;
    if (kind === null) {
      return;
    }
    elements.bannerTitle.textContent = PROBLEMS[kind].title;
    elements.bannerDetail.textContent = PROBLEMS[kind].detail;
    if (!state.loaded) {
      setPlaceholders(PROBLEMS[kind].placeholder);
    }
  }

  function expensesPath() {
    const query = new URLSearchParams(state.filters).toString();
    return query === "" ? "/expenses" : `/expenses?${query}`;
  }

  // Pide a la API las cinco secciones y las vuelve a pintar.
  async function refreshAll() {
    const [roommates, expenses, payments, balances, summary] = await Promise.all([
      request("GET", "/roommates"),
      request("GET", expensesPath()),
      request("GET", "/payments"),
      request("GET", "/balances"),
      request("GET", "/summary"),
    ]);
    state.roommates = roommates;
    state.expenses = expenses;
    state.payments = payments;
    state.balances = balances.balances;
    state.suggestedPayments = balances.suggested_payments;
    state.summary = summary;
    state.loaded = true;
    renderAll();
    setPlaceholders(null);
  }

  function renderAll() {
    renderRoommates();
    renderRoommateControls();
    renderExpenses();
    renderPayments();
    renderBalances();
    renderSummary();
    applyFormAvailability();
  }

  /*
   * Actualiza la página después de un cambio que ya se guardó. Si la
   * actualización falla, no lo presenta como un fallo del cambio: avisa de que
   * se guardó y deja el aviso fijo, que reintenta hasta poner los datos al día.
   */
  async function refreshAfterSave() {
    try {
      await refreshAll();
    } catch (error) {
      setProblem(problemOf(error));
      showToast("warning", SAVED_NOT_REFRESHED_MESSAGE);
    }
  }

  // Vuelve a cargar todo cuando el problema vigente parece resuelto.
  async function recoverData() {
    const previous = state.problem;
    if (previous === "offline") {
      setPlaceholders(LOADING_TEXT);
    }
    await refreshAll();
    setProblem(null);
    showToast("success", PROBLEMS[previous].recovered);
  }

  /*
   * Consulta el estado del servidor. Si deja de responder, muestra el aviso
   * fijo; si vuelve a responder, lo quita y recarga todas las secciones.
   */
  async function checkConnection(announceFailure) {
    if (state.checkingConnection) {
      return;
    }
    state.checkingConnection = true;
    try {
      try {
        await request("GET", "/health", undefined, HEALTH_TIMEOUT_MS);
      } catch (error) {
        setProblem("offline");
        if (announceFailure) {
          showToast("error", CONNECTION_MESSAGE);
        }
        return;
      }
      if (state.problem !== null) {
        try {
          await recoverData();
        } catch (error) {
          if (state.loaded) {
            setPlaceholders(null);
          }
          setProblem(problemOf(error));
          if (announceFailure) {
            reportError(error, null);
          }
        }
      }
    } finally {
      state.checkingConnection = false;
    }
  }

  // --- Acciones dentro de una fila ---------------------------------------

  function roommateName(roommateId) {
    const found = state.roommates.find((roommate) => roommate.id === roommateId);
    return found ? found.name : `Roomie ${roommateId}`;
  }

  function setRowAction(action) {
    state.rowAction = action;
    renderRoommates();
    renderExpenses();
    renderPayments();
  }

  function isRowAction(kind, id, mode) {
    const action = state.rowAction;
    return action !== null && action.kind === kind && action.id === id && action.mode === mode;
  }

  // Cierra la acción abierta en una fila y devuelve el foco al botón que la abrió.
  function closeRowAction() {
    const action = state.rowAction;
    if (action === null) {
      return;
    }
    setRowAction(null);
    const buttonName = action.mode === "rename" ? "rename" : "delete";
    focusByTestId(`${action.kind}-${buttonName}-button-${action.id}`);
  }

  // Abre la confirmación de borrado de una fila, con el foco en «Cancelar».
  function openDeleteConfirm(kind, id) {
    setRowAction({ kind, id, mode: "delete" });
    focusByTestId(`${kind}-delete-confirm-${id}-no`);
  }

  function buildConfirm(question, testIdPrefix, onConfirm) {
    const textId = `${testIdPrefix}-text`;
    const yesButton = createButton("Sí, eliminar", "", "button-danger button-small", `${testIdPrefix}-yes`);
    const noButton = createButton("Cancelar", "", "button-secondary button-small", `${testIdPrefix}-no`);
    yesButton.addEventListener("click", () => withBusyButton(yesButton, onConfirm));
    noButton.addEventListener("click", closeRowAction);
    return createElement(
      "div",
      { className: "confirm", testId: testIdPrefix, attributes: { role: "group", "aria-labelledby": textId } },
      [
        createElement("p", { className: "confirm-text", text: question, attributes: { id: textId } }),
        createElement("div", { className: "row-actions" }, [yesButton, noButton]),
      ]
    );
  }

  // --- Roomies -----------------------------------------------------------

  function buildRenameForm(roommate) {
    const inputId = `roommate-rename-${roommate.id}`;
    const errorId = `${inputId}-error`;
    const input = createElement("input", {
      testId: `roommate-rename-input-${roommate.id}`,
      attributes: { type: "text", id: inputId, name: "name", autocomplete: "off", "aria-describedby": errorId },
    });
    // Si la fila se repinta mientras se escribe, se conserva lo escrito.
    const draft = state.rowAction !== null ? state.rowAction.draft : undefined;
    input.value = draft === undefined ? roommate.name : draft;
    input.addEventListener("input", () => {
      if (isRowAction("roommate", roommate.id, "rename")) {
        state.rowAction.draft = input.value;
      }
    });
    const errorNode = createElement("p", {
      className: "field-error",
      testId: `roommate-rename-error-${roommate.id}`,
      attributes: { id: errorId, hidden: "" },
    });
    const saveButton = createButton(
      "Guardar nombre", "", "button-primary button-small", `roommate-rename-save-button-${roommate.id}`, "submit"
    );
    const cancelButton = createButton(
      "Cancelar", "", "button-secondary button-small", `roommate-rename-cancel-button-${roommate.id}`
    );
    cancelButton.addEventListener("click", closeRowAction);

    const form = createElement(
      "form",
      {
        className: "form rename-form",
        testId: `roommate-rename-form-${roommate.id}`,
        attributes: { method: "dialog", novalidate: "" },
      },
      [
        createElement("div", { className: "field" }, [
          createElement("label", { text: `Nombre nuevo de ${roommate.name}`, attributes: { for: inputId } }),
          input,
          errorNode,
        ]),
        createElement("div", { className: "form-actions" }, [saveButton, cancelButton]),
      ]
    );
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      withBusyButton(saveButton, () => renameRoommate(roommate, input.value, inputId));
    });
    return form;
  }

  function buildRoommateRow(roommate) {
    const row = createElement("li", { className: "roommate-row", testId: `roommate-row-${roommate.id}` });
    if (isRowAction("roommate", roommate.id, "rename")) {
      row.classList.add("roommate-row-open");
      row.append(buildRenameForm(roommate));
      return row;
    }

    row.append(
      createElement("span", {
        className: "roommate-name",
        text: roommate.name,
        testId: `roommate-name-${roommate.id}`,
      })
    );
    if (isRowAction("roommate", roommate.id, "delete")) {
      row.classList.add("roommate-row-open");
      row.append(
        buildConfirm(
          `¿Eliminar a «${roommate.name}»? No se puede deshacer.`,
          `roommate-delete-confirm-${roommate.id}`,
          () => deleteRoommate(roommate)
        )
      );
      return row;
    }

    const renameButton = createButton(
      "Cambiar nombre", `de ${roommate.name}`, "button-secondary button-small", `roommate-rename-button-${roommate.id}`
    );
    const deleteButton = createButton(
      "Eliminar", `a ${roommate.name}`, "button-secondary button-small", `roommate-delete-button-${roommate.id}`
    );
    renameButton.addEventListener("click", () => {
      setRowAction({ kind: "roommate", id: roommate.id, mode: "rename" });
      const input = byId(`roommate-rename-${roommate.id}`);
      input.focus();
      input.select();
    });
    deleteButton.addEventListener("click", () => openDeleteConfirm("roommate", roommate.id));
    row.append(createElement("span", { className: "row-actions" }, [renameButton, deleteButton]));
    return row;
  }

  function renderRoommates() {
    // Si el foco está en el campo de cambio de nombre, se recuerda para devolverlo.
    const active = document.activeElement;
    const focusedId =
      active !== null && elements.roommateList.contains(active) && active.tagName === "INPUT" ? active.id : null;
    const selection = focusedId === null ? null : [active.selectionStart, active.selectionEnd];

    elements.roommateList.replaceChildren(...state.roommates.map(buildRoommateRow));
    elements.roommateEmpty.hidden = state.roommates.length > 0;

    if (focusedId !== null) {
      const restored = byId(focusedId);
      if (restored !== null) {
        restored.focus();
        restored.setSelectionRange(selection[0], selection[1]);
      }
    }
  }

  function fillRoommateSelect(select, placeholder, fallbackIndex) {
    const previous = select.value;
    const options = [];
    if (placeholder !== null) {
      options.push(createElement("option", { text: placeholder, attributes: { value: "" } }));
    }
    for (const roommate of state.roommates) {
      options.push(createElement("option", { text: roommate.name, attributes: { value: String(roommate.id) } }));
    }
    select.replaceChildren(...options);
    if (previous !== "" && options.some((option) => option.value === previous)) {
      select.value = previous;
    } else if (fallbackIndex !== undefined && fallbackIndex < options.length) {
      select.selectedIndex = fallbackIndex;
    }
  }

  function renderParticipantOptions() {
    const previous = new Map();
    for (const checkbox of elements.expenseParticipants.querySelectorAll("input")) {
      previous.set(checkbox.value, checkbox.checked);
    }
    const choices = state.roommates.map((roommate) => {
      const checkboxId = `expense-participant-${roommate.id}`;
      const checkbox = createElement("input", {
        testId: `expense-participant-checkbox-${roommate.id}`,
        attributes: { type: "checkbox", id: checkboxId, name: "participant_ids", value: String(roommate.id) },
      });
      const key = String(roommate.id);
      checkbox.checked = previous.has(key) ? previous.get(key) : state.editingExpense === null;
      return createElement("label", { className: "choice", attributes: { for: checkboxId } }, [
        checkbox,
        createElement("span", { text: roommate.name }),
      ]);
    });
    elements.expenseParticipants.replaceChildren(...choices);
  }

  // Desplegables y casillas que dependen de la lista de roomies.
  function renderRoommateControls() {
    fillRoommateSelect(elements.expensePaidBy, null, 0);
    fillRoommateSelect(elements.filterPaidBy, "Cualquiera");
    fillRoommateSelect(elements.filterParticipant, "Cualquiera");
    fillRoommateSelect(elements.paymentFrom, null, 0);
    fillRoommateSelect(elements.paymentTo, null, 1);
    renderParticipantOptions();
  }

  async function addRoommate() {
    clearFieldErrors(ROOMMATE_FIELDS);
    try {
      const created = await request("POST", "/roommates", { name: elements.roommateName.value });
      elements.roommateName.value = "";
      showToast("success", `Se agregó a «${created.name}».`);
      await refreshAfterSave();
    } catch (error) {
      reportError(error, ROOMMATE_FIELDS);
    }
    elements.roommateName.focus();
  }

  async function renameRoommate(roommate, newName, inputId) {
    const fieldMap = { name: inputId };
    clearFieldErrors(fieldMap);
    try {
      const updated = await request("PATCH", `/roommates/${roommate.id}`, { name: newName });
      state.rowAction = null;
      showToast("success", `«${roommate.name}» ahora se llama «${updated.name}».`);
      await refreshAfterSave();
      focusByTestId(`roommate-rename-button-${roommate.id}`);
    } catch (error) {
      reportError(error, fieldMap);
    }
  }

  async function deleteRoommate(roommate) {
    try {
      await request("DELETE", `/roommates/${roommate.id}`);
      state.rowAction = null;
      showToast("success", `Se eliminó a «${roommate.name}».`);
      await refreshAfterSave();
      elements.roommateName.focus();
    } catch (error) {
      setRowAction(null);
      reportError(error, null);
      focusByTestId(`roommate-delete-button-${roommate.id}`);
    }
  }

  // --- Gastos: formulario ------------------------------------------------

  function checkedParticipantIds() {
    return Array.from(elements.expenseParticipants.querySelectorAll("input:checked"))
      .map((checkbox) => Number.parseInt(checkbox.value, 10))
      .sort((first, second) => first - second);
  }

  function selectedRoommateId(select) {
    return select.value === "" ? null : Number.parseInt(select.value, 10);
  }

  function resetExpenseForm() {
    state.editingExpense = null;
    clearFieldErrors(EXPENSE_FIELDS);
    elements.expenseDescription.value = "";
    elements.expenseAmount.value = "";
    elements.expenseDate.value = todayIso();
    elements.expenseCategory.selectedIndex = 0;
    elements.expensePaidBy.selectedIndex = 0;
    for (const checkbox of elements.expenseParticipants.querySelectorAll("input")) {
      checkbox.checked = true;
    }
    elements.expenseFormTitle.textContent = "Registrar un gasto";
    elements.expenseSubmit.textContent = "Guardar gasto";
    elements.expenseCancelEdit.hidden = true;
    elements.expenseForm.classList.remove("form-editing");
  }

  function startExpenseEdit(expense) {
    state.rowAction = null;
    state.editingExpense = expense;
    clearFieldErrors(EXPENSE_FIELDS);
    elements.expenseDescription.value = expense.description;
    elements.expenseAmount.value = centsToInputText(expense.amount_cents);
    elements.expenseDate.value = expense.date;
    elements.expenseCategory.value = expense.category;
    elements.expensePaidBy.value = String(expense.paid_by_id);
    for (const checkbox of elements.expenseParticipants.querySelectorAll("input")) {
      checkbox.checked = expense.participant_ids.includes(Number.parseInt(checkbox.value, 10));
    }
    elements.expenseFormTitle.textContent = `Editar el gasto «${expense.description}»`;
    elements.expenseSubmit.textContent = "Guardar cambios";
    elements.expenseCancelEdit.hidden = false;
    elements.expenseForm.classList.add("form-editing");
    renderRoommates();
    renderExpenses();
    renderPayments();
    elements.expenseForm.scrollIntoView({ block: "start" });
    elements.expenseDescription.focus();
  }

  function cancelExpenseEdit() {
    const edited = state.editingExpense;
    resetExpenseForm();
    renderExpenses();
    if (edited !== null) {
      focusByTestId(`expense-edit-button-${edited.id}`);
    }
  }

  // Lee el formulario. Devuelve null si el monto no tiene un formato válido.
  function readExpenseForm() {
    const cents = readAmount(elements.expenseAmount, EXPENSE_FIELDS.amount_cents);
    if (cents === null) {
      return null;
    }
    return {
      description: elements.expenseDescription.value,
      amount_cents: cents,
      date: elements.expenseDate.value,
      category: elements.expenseCategory.value,
      paid_by_id: selectedRoommateId(elements.expensePaidBy),
      participant_ids: checkedParticipantIds(),
    };
  }

  function sameIds(first, second) {
    return first.length === second.length && first.every((value, index) => value === second[index]);
  }

  // Campos del formulario que difieren del gasto original.
  function changedExpenseFields(original, values) {
    const changes = {};
    if (values.description.trim() !== original.description) {
      changes.description = values.description;
    }
    if (values.amount_cents !== original.amount_cents) {
      changes.amount_cents = values.amount_cents;
    }
    if (values.date !== "" && values.date !== original.date) {
      changes.date = values.date;
    }
    if (values.category !== original.category) {
      changes.category = values.category;
    }
    if (values.paid_by_id !== original.paid_by_id) {
      changes.paid_by_id = values.paid_by_id;
    }
    if (!sameIds(values.participant_ids, original.participant_ids)) {
      changes.participant_ids = values.participant_ids;
    }
    return changes;
  }

  async function submitExpense() {
    clearFieldErrors(EXPENSE_FIELDS);
    const values = readExpenseForm();
    if (values === null) {
      return;
    }
    try {
      if (state.editingExpense === null) {
        const body = { ...values };
        if (body.date === "") {
          delete body.date;
        }
        const created = await request("POST", "/expenses", body);
        resetExpenseForm();
        showToast("success", `Se registró el gasto «${created.description}».`);
      } else {
        const original = state.editingExpense;
        const changes = changedExpenseFields(original, values);
        if (Object.keys(changes).length === 0) {
          showToast("info", "No hay cambios que guardar.");
          return;
        }
        const updated = await request("PATCH", `/expenses/${original.id}`, changes);
        resetExpenseForm();
        showToast("success", `Se guardaron los cambios del gasto «${updated.description}».`);
      }
      await refreshAfterSave();
      elements.expenseDescription.focus();
    } catch (error) {
      reportError(error, EXPENSE_FIELDS);
    }
  }

  // --- Gastos: filtros y lista -------------------------------------------

  function readFilters() {
    const filters = {};
    const values = {
      category: elements.filterCategory.value,
      paid_by_id: elements.filterPaidBy.value,
      participant_id: elements.filterParticipant.value,
      date_from: elements.filterDateFrom.value,
      date_to: elements.filterDateTo.value,
    };
    for (const [name, value] of Object.entries(values)) {
      if (value !== "") {
        filters[name] = value;
      }
    }
    return filters;
  }

  function hasFilters() {
    return Object.keys(state.filters).length > 0;
  }

  async function loadExpenses() {
    state.expenses = await request("GET", expensesPath());
    renderExpenses();
  }

  async function applyFilters() {
    clearFieldErrors(FILTER_FIELDS);
    const previous = state.filters;
    state.filters = readFilters();
    try {
      await loadExpenses();
    } catch (error) {
      state.filters = previous;
      reportError(error, FILTER_FIELDS);
    }
  }

  async function clearFilters() {
    clearFieldErrors(FILTER_FIELDS);
    elements.filterForm.reset();
    state.filters = {};
    try {
      await loadExpenses();
      showToast("info", "Se quitaron los filtros.");
    } catch (error) {
      reportError(error, FILTER_FIELDS);
    }
  }

  function buildExpenseRow(expense) {
    const sharesText = expense.shares
      .map((share) => `${roommateName(share.roommate_id)} ${formatMoney(share.share_cents)}`)
      .join(" · ");
    const row = createElement("li", { className: "record", testId: `expense-row-${expense.id}` }, [
      createElement("div", { className: "record-main" }, [
        createElement("p", {
          className: "record-title",
          text: expense.description,
          testId: `expense-description-${expense.id}`,
        }),
        createElement("p", {
          className: "record-amount amount",
          text: formatMoney(expense.amount_cents),
          testId: `expense-amount-${expense.id}`,
        }),
      ]),
      createElement("p", { className: "record-meta" }, [
        createElement("time", { text: formatDate(expense.date), attributes: { datetime: expense.date } }),
        createElement("span", { className: "tag", text: CATEGORY_LABELS[expense.category] || expense.category }),
        createElement("span", {
          text: `Pagó ${roommateName(expense.paid_by_id)}`,
          testId: `expense-paid-by-${expense.id}`,
        }),
      ]),
      createElement("p", { className: "record-shares", testId: `expense-shares-${expense.id}` }, [
        createElement("span", { className: "record-shares-label", text: "Partes: " }),
        sharesText,
      ]),
    ]);

    if (state.editingExpense !== null && state.editingExpense.id === expense.id) {
      row.classList.add("record-editing");
      row.append(
        createElement("p", {
          className: "record-note",
          text: "Editando este gasto en el formulario de arriba.",
          testId: `expense-editing-note-${expense.id}`,
        })
      );
      return row;
    }

    if (isRowAction("expense", expense.id, "delete")) {
      row.append(
        buildConfirm(
          `¿Eliminar el gasto «${expense.description}»? No se puede deshacer.`,
          `expense-delete-confirm-${expense.id}`,
          () => deleteExpense(expense)
        )
      );
      return row;
    }

    const editButton = createButton(
      "Editar", `el gasto ${expense.description}`, "button-secondary button-small", `expense-edit-button-${expense.id}`
    );
    const deleteButton = createButton(
      "Eliminar", `el gasto ${expense.description}`, "button-secondary button-small", `expense-delete-button-${expense.id}`
    );
    editButton.addEventListener("click", () => startExpenseEdit(expense));
    deleteButton.addEventListener("click", () => openDeleteConfirm("expense", expense.id));
    row.append(createElement("div", { className: "row-actions" }, [editButton, deleteButton]));
    return row;
  }

  function renderExpenses() {
    elements.expenseList.replaceChildren(...state.expenses.map(buildExpenseRow));
    elements.expenseEmpty.hidden = state.expenses.length > 0;
    elements.expenseEmpty.textContent = hasFilters()
      ? "Ningún gasto cumple los filtros. Prueba a quitarlos."
      : "Todavía no hay gastos registrados.";
  }

  async function deleteExpense(expense) {
    try {
      await request("DELETE", `/expenses/${expense.id}`);
      state.rowAction = null;
      showToast("success", `Se eliminó el gasto «${expense.description}».`);
      await refreshAfterSave();
      elements.expenseListTitle.focus();
    } catch (error) {
      setRowAction(null);
      reportError(error, null);
      focusByTestId(`expense-delete-button-${expense.id}`);
    }
  }

  // --- Saldos y pagos sugeridos ------------------------------------------

  /*
   * El saldo lo calcula la API. Aquí solo se elige el texto según su signo:
   * positivo, le deben; negativo, debe; cero, al corriente.
   */
  function balanceStatus(balanceCents) {
    if (balanceCents > 0) {
      return { text: `le deben ${formatMoney(balanceCents)}`, className: "balance-positive" };
    }
    if (balanceCents < 0) {
      return { text: `debe ${formatMoney(balanceCents)}`, className: "balance-negative" };
    }
    return { text: "al corriente", className: "balance-settled" };
  }

  function buildBalanceRow(balance) {
    const status = balanceStatus(balance.balance_cents);
    return createElement("li", { className: "balance-row", testId: `balance-row-${balance.roommate_id}` }, [
      createElement("span", { className: "balance-name", text: balance.name }),
      createElement("span", {
        className: `balance-status ${status.className}`,
        text: status.text,
        testId: `balance-status-${balance.roommate_id}`,
      }),
    ]);
  }

  function buildSuggestionRow(suggestion, index) {
    const button = createButton(
      "Registrar este pago",
      `de ${suggestion.from_name} a ${suggestion.to_name}`,
      "button-primary button-small",
      `suggested-payment-register-button-${index}`
    );
    button.addEventListener("click", () => withBusyButton(button, () => registerSuggestedPayment(suggestion)));
    return createElement("li", { className: "suggestion-row", testId: `suggested-payment-row-${index}` }, [
      createElement("p", { className: "suggestion-text" }, [
        createElement("span", {
          className: "suggestion-who",
          text: `${suggestion.from_name} le paga a ${suggestion.to_name}`,
        }),
        createElement("span", { className: "amount", text: formatMoney(suggestion.amount_cents) }),
      ]),
      button,
    ]);
  }

  function renderBalances() {
    elements.balanceList.replaceChildren(...state.balances.map(buildBalanceRow));
    elements.balanceEmpty.hidden = state.balances.length > 0;
    elements.suggestionList.replaceChildren(...state.suggestedPayments.map(buildSuggestionRow));
    elements.balancesSettled.hidden = state.balances.length === 0 || state.suggestedPayments.length > 0;
  }

  // Registra con un clic un pago sugerido, con la fecha de hoy.
  async function registerSuggestedPayment(suggestion) {
    try {
      await request("POST", "/payments", {
        from_roommate_id: suggestion.from_roommate_id,
        to_roommate_id: suggestion.to_roommate_id,
        amount_cents: suggestion.amount_cents,
      });
      showToast(
        "success",
        `Se registró el pago de ${suggestion.from_name} a ${suggestion.to_name} por ${formatMoney(suggestion.amount_cents)}.`
      );
      await refreshAfterSave();
      // El botón pulsado desaparece al repintar la lista: el foco va a su título.
      elements.suggestionTitle.focus();
    } catch (error) {
      reportError(error, null);
    }
  }

  // --- Resumen -----------------------------------------------------------

  function renderSummary() {
    if (state.summary === null) {
      return;
    }
    elements.summaryTotal.textContent = formatMoney(state.summary.total_cents);
    elements.summaryRows.replaceChildren(
      ...state.summary.by_category.map((entry) =>
        createElement("tr", { testId: `summary-category-${entry.category}` }, [
          createElement("th", {
            text: CATEGORY_LABELS[entry.category] || entry.category,
            attributes: { scope: "row" },
          }),
          createElement("td", { className: "cell-amount", text: formatMoney(entry.total_cents) }),
        ])
      )
    );
  }

  // --- Pagos -------------------------------------------------------------

  function paymentTitle(payment) {
    return `${roommateName(payment.from_roommate_id)} le pagó a ${roommateName(payment.to_roommate_id)}`;
  }

  function buildPaymentRow(payment) {
    const row = createElement("li", { className: "record", testId: `payment-row-${payment.id}` }, [
      createElement("div", { className: "record-main" }, [
        createElement("p", {
          className: "record-title",
          text: paymentTitle(payment),
          testId: `payment-title-${payment.id}`,
        }),
        createElement("p", {
          className: "record-amount amount",
          text: formatMoney(payment.amount_cents),
          testId: `payment-amount-${payment.id}`,
        }),
      ]),
      createElement("p", { className: "record-meta" }, [
        createElement("time", { text: formatDate(payment.date), attributes: { datetime: payment.date } }),
      ]),
    ]);

    if (isRowAction("payment", payment.id, "delete")) {
      row.append(
        buildConfirm(
          `¿Eliminar el pago de ${formatMoney(payment.amount_cents)} en el que ${paymentTitle(payment)}? No se puede deshacer.`,
          `payment-delete-confirm-${payment.id}`,
          () => deletePayment(payment)
        )
      );
      return row;
    }

    const deleteButton = createButton(
      "Eliminar",
      `el pago de ${roommateName(payment.from_roommate_id)} a ${roommateName(payment.to_roommate_id)}`,
      "button-secondary button-small",
      `payment-delete-button-${payment.id}`
    );
    deleteButton.addEventListener("click", () => openDeleteConfirm("payment", payment.id));
    row.append(createElement("div", { className: "row-actions" }, [deleteButton]));
    return row;
  }

  function renderPayments() {
    elements.paymentList.replaceChildren(...state.payments.map(buildPaymentRow));
    elements.paymentEmpty.hidden = state.payments.length > 0;
  }

  async function submitPayment() {
    clearFieldErrors(PAYMENT_FIELDS);
    const cents = readAmount(elements.paymentAmount, PAYMENT_FIELDS.amount_cents);
    if (cents === null) {
      return;
    }
    const body = {
      from_roommate_id: selectedRoommateId(elements.paymentFrom),
      to_roommate_id: selectedRoommateId(elements.paymentTo),
      amount_cents: cents,
    };
    if (elements.paymentDate.value !== "") {
      body.date = elements.paymentDate.value;
    }
    try {
      const created = await request("POST", "/payments", body);
      elements.paymentAmount.value = "";
      elements.paymentDate.value = todayIso();
      showToast("success", `Se registró el pago: ${paymentTitle(created)} ${formatMoney(created.amount_cents)}.`);
      await refreshAfterSave();
      elements.paymentAmount.focus();
    } catch (error) {
      reportError(error, PAYMENT_FIELDS);
    }
  }

  async function deletePayment(payment) {
    try {
      await request("DELETE", `/payments/${payment.id}`);
      state.rowAction = null;
      showToast("success", `Se eliminó el pago de ${formatMoney(payment.amount_cents)}.`);
      await refreshAfterSave();
      elements.paymentListTitle.focus();
    } catch (error) {
      setRowAction(null);
      reportError(error, null);
      focusByTestId(`payment-delete-button-${payment.id}`);
    }
  }

  // --- Cancelación con Escape --------------------------------------------

  function handleEscape(event) {
    if (event.key !== "Escape") {
      return;
    }
    if (state.rowAction !== null) {
      event.preventDefault();
      closeRowAction();
    } else if (state.editingExpense !== null) {
      event.preventDefault();
      cancelExpenseEdit();
    } else if (dismissToasts()) {
      // Sin nada que cancelar, Escape cierra los avisos sin tener que llegar a «Cerrar».
      event.preventDefault();
    }
  }

  // --- Arranque ----------------------------------------------------------

  function bindEvents() {
    elements.roommateForm.addEventListener("submit", (event) => {
      event.preventDefault();
      withBusyButton(elements.roommateAddButton, addRoommate);
    });
    elements.expenseForm.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!elements.expenseSubmit.disabled) {
        withBusyButton(elements.expenseSubmit, submitExpense);
      }
    });
    elements.expenseCancelEdit.addEventListener("click", cancelExpenseEdit);
    elements.filterForm.addEventListener("submit", (event) => {
      event.preventDefault();
      withBusyButton(elements.filterApply, applyFilters);
    });
    elements.filterClear.addEventListener("click", () => withBusyButton(elements.filterClear, clearFilters));
    elements.paymentForm.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!elements.paymentSubmit.disabled) {
        withBusyButton(elements.paymentSubmit, submitPayment);
      }
    });
    elements.connectionRetry.addEventListener("click", () =>
      withBusyButton(elements.connectionRetry, () => checkConnection(true))
    );
    document.addEventListener("keydown", handleEscape);
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) {
        checkConnection(false);
      }
    });
  }

  async function start() {
    bindEvents();
    elements.expenseDate.value = todayIso();
    elements.paymentDate.value = todayIso();
    applyFormAvailability();
    setPlaceholders(LOADING_TEXT);
    try {
      await refreshAll();
    } catch (error) {
      reportError(error, null);
      setProblem(problemOf(error));
    }
    window.setInterval(() => {
      if (!document.hidden) {
        checkConnection(false);
      }
    }, HEALTH_INTERVAL_MS);
  }

  start();
})();
