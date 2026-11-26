/** Fired by a page once it is on screen: the page transition waits for it. */
export const ARRIVE = "ggy:arrive";
/** Fired as a page is left: the menu, and anything else transient, closes. */
export const LEAVE = "ggy:leave";
/** Fired once a page change has finished and the new page is settled on screen. */
export const SETTLE = "ggy:settle";
/** Fired part-way through a page change, as the new page rises into view: arrivals may start. */
export const ENTER = "ggy:enter";
