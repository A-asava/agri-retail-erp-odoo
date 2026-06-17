/** @odoo-module **/

export const AGRI_POS_ORDER_FIELDS = Object.freeze([
    "agri_duka_id",
    "agri_farmer_id",
    "agri_order_mode",
    "agri_mobile_reference",
    "agri_notes",
]);

export const AGRI_POS_ORDER_MODES = Object.freeze({
    cash: {
        key: "cash",
        label: "Cash",
        requiresFarmer: false,
        requiresMobileReference: false,
        allowsCredit: false,
    },
    mobile_money: {
        key: "mobile_money",
        label: "Mobile Money",
        requiresFarmer: false,
        requiresMobileReference: true,
        allowsCredit: false,
    },
    credit: {
        key: "credit",
        label: "Credit",
        requiresFarmer: true,
        requiresMobileReference: false,
        allowsCredit: true,
    },
    mixed: {
        key: "mixed",
        label: "Mixed",
        requiresFarmer: true,
        requiresMobileReference: true,
        allowsCredit: true,
    },
});

export const AGRI_POS_DEFAULT_CONTEXT = Object.freeze({
    agri_duka_id: false,
    agri_farmer_id: false,
    agri_order_mode: "cash",
    agri_mobile_reference: false,
    agri_notes: false,
});

export function normalizeAgriMobileReference(reference) {
    return reference ? String(reference).trim().toUpperCase() : reference;
}

export function normalizeAgriOrderMode(orderMode) {
    return AGRI_POS_ORDER_MODES[orderMode] ? orderMode : "cash";
}

export function getAgriOrderModeLabel(orderMode) {
    return AGRI_POS_ORDER_MODES[normalizeAgriOrderMode(orderMode)].label;
}

export function getAgriOrderModePolicy(orderMode) {
    return AGRI_POS_ORDER_MODES[normalizeAgriOrderMode(orderMode)];
}

export function buildAgriOrderContext({
    dukaId = false,
    farmerId = false,
    orderMode = "cash",
    mobileReference = false,
    notes = false,
} = {}) {
    const normalizedMode = normalizeAgriOrderMode(orderMode);

    return {
        agri_duka_id: dukaId || false,
        agri_farmer_id: farmerId || false,
        agri_order_mode: normalizedMode,
        agri_mobile_reference: normalizeAgriMobileReference(mobileReference) || false,
        agri_notes: notes || false,
    };
}

export function buildAgriOrderContextFromOrder(order = {}) {
    const getValue = (key, fallback = false) => {
        if (!order) {
            return fallback;
        }
        if (typeof order.get === "function") {
            return order.get(key) || fallback;
        }
        return order[key] || fallback;
    };

    return buildAgriOrderContext({
        dukaId: getValue("agri_duka_id"),
        farmerId: getValue("agri_farmer_id"),
        orderMode: getValue("agri_order_mode", "cash"),
        mobileReference: getValue("agri_mobile_reference"),
        notes: getValue("agri_notes"),
    });
}

export function buildAgriOrderSummary({
    dukaName = false,
    farmerName = false,
    farmerCreditStatus = false,
    orderMode = "cash",
    mobileReference = false,
    inputLineCount = 0,
    inputQuantity = 0,
    inputAmount = 0,
    currencySymbol = "",
} = {}) {
    const normalizedMode = normalizeAgriOrderMode(orderMode);

    return {
        dukaName: dukaName || "No duka selected",
        farmerName: farmerName || "Walk-in customer",
        farmerCreditStatus: farmerCreditStatus || "not set",
        orderMode: normalizedMode,
        orderModeLabel: getAgriOrderModeLabel(normalizedMode),
        mobileReference: normalizeAgriMobileReference(mobileReference) || "Not captured",
        inputLineCount: Number(inputLineCount || 0),
        inputQuantity: Number(inputQuantity || 0),
        inputAmount: Number(inputAmount || 0),
        currencySymbol: currencySymbol || "",
    };
}

export function getAgriOrderWarnings({
    dukaId = false,
    farmerId = false,
    orderMode = "cash",
    mobileReference = false,
    hasAgriInputLines = false,
    farmerCreditStatus = false,
} = {}) {
    const warnings = [];
    const modePolicy = getAgriOrderModePolicy(orderMode);
    const normalizedMobileReference = normalizeAgriMobileReference(mobileReference);

    if (hasAgriInputLines && !dukaId) {
        warnings.push("Select a duka before selling agri input products.");
    }
    if (modePolicy.requiresFarmer && !farmerId) {
        warnings.push("Select a farmer for credit or mixed payment POS orders.");
    }
    if (modePolicy.requiresMobileReference && !normalizedMobileReference) {
        warnings.push("Capture the mobile money reference before payment validation.");
    }
    if (modePolicy.allowsCredit && farmerCreditStatus === "blocked") {
        warnings.push("This farmer is blocked for credit transactions.");
    }

    return warnings;
}

export function isAgriOrderContextComplete(context = {}) {
    return getAgriOrderWarnings({
        dukaId: context.agri_duka_id,
        farmerId: context.agri_farmer_id,
        orderMode: context.agri_order_mode,
        mobileReference: context.agri_mobile_reference,
        hasAgriInputLines: Boolean(context.hasAgriInputLines),
        farmerCreditStatus: context.farmerCreditStatus,
    }).length === 0;
}

export function serializeAgriOrderForBackend(context = {}) {
    const normalized = buildAgriOrderContext({
        dukaId: context.agri_duka_id,
        farmerId: context.agri_farmer_id,
        orderMode: context.agri_order_mode,
        mobileReference: context.agri_mobile_reference,
        notes: context.agri_notes,
    });

    return AGRI_POS_ORDER_FIELDS.reduce((payload, fieldName) => {
        payload[fieldName] = normalized[fieldName] || false;
        return payload;
    }, {});
}
