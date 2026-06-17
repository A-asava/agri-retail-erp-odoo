/** @odoo-module **/

export const AGRI_POS_ORDER_FIELDS = Object.freeze([
    "agri_duka_id",
    "agri_farmer_id",
    "agri_order_mode",
    "agri_mobile_reference",
    "agri_notes",
]);

export function normalizeAgriMobileReference(reference) {
    return reference ? String(reference).trim().toUpperCase() : reference;
}

export function buildAgriOrderContext({
    dukaId = false,
    farmerId = false,
    orderMode = "cash",
    mobileReference = false,
    notes = false,
} = {}) {
    return {
        agri_duka_id: dukaId || false,
        agri_farmer_id: farmerId || false,
        agri_order_mode: orderMode || "cash",
        agri_mobile_reference: normalizeAgriMobileReference(mobileReference) || false,
        agri_notes: notes || false,
    };
}
