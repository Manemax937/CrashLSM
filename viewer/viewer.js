(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const requiredKeys = ["version", "meta", "operations", "trace", "states", "crash", "verdict"];
  let failure = null;
  let currentStep = 0;

  function showError(message) {
    const panel = $("error-panel");
    panel.textContent = message;
    panel.hidden = false;
  }

  function validate(data) {
    if (!data || typeof data !== "object" || requiredKeys.some((key) => !(key in data))) {
      throw new Error("This file is not a CrashLSM failure (required fields are missing).");
    }
    if (data.version !== 1 || !Array.isArray(data.trace) || !Array.isArray(data.states) ||
        data.states.length !== data.trace.length + 1 || !data.meta || !data.verdict) {
      throw new Error("This file is not a supported CrashLSM failure (version 1).");
    }
  }

  function text(parent, tag, value, className) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    node.textContent = value == null ? "" : String(value);
    parent.append(node);
    return node;
  }

  function renderMetadata() {
    const target = $("metadata");
    target.replaceChildren();
    [
      ["Bug", failure.meta.bug || "none"],
      ["Model", failure.meta.model],
      ["Seed", failure.meta.seed],
      ["Invariant", failure.verdict.invariant],
      ["Trace", failure.meta.trace_hash],
    ].forEach(([name, value]) => {
      text(target, "dt", name);
      text(target, "dd", value);
    });
    $("subtitle").textContent =
      `${failure.meta.engine} · ${failure.meta.model} · ${failure.trace.length} trace steps`;
  }

  function renderVerdict() {
    $("invariant").textContent = failure.verdict.invariant;
    $("message").textContent = failure.verdict.message;
    const target = $("state-comparison");
    target.replaceChildren();
    const table = text(target, "table", "", "state-table");
    const head = text(table, "thead", "");
    const headRow = text(head, "tr", "");
    ["Key", "Recovered", "Expected"].forEach((value) => text(headRow, "th", value));
    const body = text(table, "tbody", "");
    const recovered = failure.verdict.recovered || {};
    const expected = failure.verdict.expected || {};
    [...new Set([...Object.keys(recovered), ...Object.keys(expected)])].sort().forEach((key) => {
      const row = text(body, "tr", "");
      const recoveredValue = recovered[key] === null || recovered[key] === undefined
        ? "∅" : recovered[key];
      const expectedValue = expected[key] === null || expected[key] === undefined
        ? "∅" : expected[key];
      text(row, "td", key);
      text(row, "td", recoveredValue, recoveredValue === expectedValue ? "" : "mismatch");
      text(row, "td", expectedValue, recoveredValue === expectedValue ? "" : "mismatch");
    });
  }

  function eventLabel(event) {
    switch (event.op) {
      case "append": return `append ${event.bytes} B → ${event.file}`;
      case "fsync": return `fsync ${event.file}`;
      case "fsync_dir": return "fsync directory";
      case "create": return `create ${event.file}`;
      case "rename": return `rename ${event.src} → ${event.dst}`;
      case "unlink": return `unlink ${event.file}`;
      case "truncate": return `truncate ${event.file} to ${event.size} B`;
      default: return event.op;
    }
  }

  function renderTimeline() {
    const target = $("timeline");
    target.replaceChildren();
    const actualCrash = Number(failure.crash.after);
    const marker = (label, className) => {
      const item = text(target, "li", label, `marker ${className || ""}`);
      item.setAttribute("aria-label", label);
    };
    const groups = failure.operations || [];
    let eventIndex = 0;
    groups.forEach((group) => {
      const item = document.createElement("li");
      item.className = "operation-group";
      const heading = text(item, "div", "", "operation-heading");
      text(heading, "span", `op ${group.n}`, "trace-number");
      text(heading, "span", group.kind, "operation-kind");
      const details = [];
      if (group.key != null) details.push(`key=${group.key}`);
      if (group.value != null) details.push(`value=${group.value}`);
      if (group.sync) details.push("sync");
      if (details.length) text(heading, "span", details.join(" "), "operation-details");
      if (group.acked) text(heading, "span", "✓ ACK", "ack");
      const steps = text(item, "ol", "", "trace-steps");
      const [start, end] = group.trace || [0, 0];
      while (eventIndex < failure.trace.length && eventIndex < start) eventIndex += 1;
      for (let i = start; i < end && i < failure.trace.length; i += 1) {
        if (i === actualCrash) marker(`CRASH after step ${i}`, "crash-marker");
        if (i === currentStep) marker(`Inspecting after step ${i}`, "inspect-marker");
        const event = failure.trace[i];
        const line = text(steps, "li", "", `trace-step${currentStep === i + 1 ? " current" : ""}`);
        text(line, "span", `${i}.`, "trace-number");
        text(line, "span", eventLabel(event));
        if (event.sectors && event.sectors.length) {
          text(line, "span", `sectors ${event.sectors.join(",")}`);
        }
        eventIndex = i + 1;
      }
      target.append(item);
    });
    if (actualCrash === failure.trace.length) marker(`CRASH after step ${actualCrash}`, "crash-marker");
    if (currentStep === failure.trace.length) marker(`Inspecting after step ${currentStep}`, "inspect-marker");
  }

  function diskFiles() {
    if (currentStep === Number(failure.crash.after)) {
      const image = $("image-mode").value === "lost"
        ? failure.crash.lost_files : failure.crash.files;
      $("disk-caption").textContent = $("image-mode").value === "lost"
        ? "Crash image with every pending change discarded."
        : "Selected failing crash image.";
      return image || {};
    }
    $("disk-caption").textContent = `State after trace step ${currentStep}.`;
    return (failure.states[currentStep] && failure.states[currentStep].files) || {};
  }

  function renderDisk() {
    const target = $("disk");
    target.replaceChildren();
    const files = diskFiles();
    const names = Object.keys(files).sort();
    if (!names.length) {
      text(target, "p", "No directory entries at this point.", "empty-state");
      return;
    }
    names.forEach((name) => {
      const file = files[name];
      const row = text(target, "article", "", "file-row");
      const heading = text(row, "div", "", "file-heading");
      text(heading, "span", name, "file-name");
      const dir = text(heading, "span", `${file.in_dir || "D"} · dir`, "directory-state state-chip");
      dir.classList.add(file.in_dir === "M" ? "memory" : file.in_dir === "L" ? "lost" : "durable");
      const sectors = text(row, "div", "", "sector-list");
      if (!file.sectors || !file.sectors.length) {
        text(sectors, "span", "no data sectors", "empty-state");
      } else {
        file.sectors.forEach((state, index) => {
          const chip = text(sectors, "span", `${state} ${index}`, "sector");
          chip.classList.add(state === "M" ? "memory" : state === "L" ? "lost" : "durable");
          chip.title = state === "D" ? "Durable" : state === "M" ? "Memory only" : "Lost in this crash image";
        });
      }
      text(row, "div", `${file.size} bytes · size ${file.size_state || "D"}`, "size-note");
    });
  }

  function render() {
    $("error-panel").hidden = true;
    $("timeline-slider").max = String(failure.trace.length);
    $("timeline-slider").value = String(currentStep);
    $("step-output").value = String(currentStep);
    renderMetadata();
    renderVerdict();
    renderTimeline();
    renderDisk();
  }

  function load(data) {
    try {
      validate(data);
      failure = data;
      currentStep = Math.min(Number(data.crash.after), data.trace.length);
      render();
    } catch (error) {
      showError(error instanceof Error ? error.message : "Unable to load this failure file.");
    }
  }

  $("timeline-slider").addEventListener("input", (event) => {
    currentStep = Number(event.target.value);
    render();
  });
  $("timeline-slider").addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      currentStep = Math.max(0, Math.min(failure.trace.length, currentStep + (event.key === "ArrowRight" ? 1 : -1)));
      render();
    }
  });
  $("image-mode").addEventListener("change", renderDisk);
  $("file-input").addEventListener("change", async (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    try {
      load(JSON.parse(await file.text()));
    } catch (error) {
      showError(error instanceof Error ? error.message : "Could not read the selected JSON file.");
    }
  });

  if (window.CRASHLSM_M2) load(window.CRASHLSM_M2);
  else {
    fetch("examples/m2.json")
      .then((response) => {
        if (!response.ok) throw new Error("M2 example was not found.");
        return response.json();
      })
      .then(load)
      .catch(() => showError("Could not load the bundled M2 example. Choose a failure.json file."));
  }
})();
