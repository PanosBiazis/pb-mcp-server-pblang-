/* Temporary fixed GTK/Unix ABI adapter for the retained PBLang dispatcher.
 * No product policy, tool execution, network listener or dynamically selected
 * native symbol. GTK prototypes here use its public C ABI (opaque pointers).
 */
#include <stddef.h>
#include <string.h>
#include <sys/socket.h>

#define ONE(name) \
    extern void name(void *); \
    int pbui_##name(void *a) { name(a); return 0; }
#define TWO_PTR(name) \
    extern void name(void *, void *); \
    int pbui_##name(void *a, void *b) { name(a,b); return 0; }
#define TWO_INT(name) \
    extern void name(void *, int); \
    int pbui_##name(void *a, int b) { name(a,b); return 0; }
#define TWO_TEXT(name) \
    extern void name(void *, const char *); \
    int pbui_##name(void *a, const char *b) { name(a,b); return 0; }

ONE(gtk_window_present)
ONE(gtk_window_destroy)
TWO_PTR(gtk_window_set_child)
TWO_PTR(gtk_box_append)
TWO_INT(gtk_widget_set_margin_top)
TWO_INT(gtk_widget_set_margin_bottom)
TWO_INT(gtk_widget_set_margin_start)
TWO_INT(gtk_widget_set_margin_end)
TWO_INT(gtk_label_set_wrap)
TWO_INT(gtk_entry_set_visibility)
TWO_INT(gtk_entry_set_max_length)
TWO_INT(gtk_widget_set_sensitive)
TWO_INT(gtk_window_set_hide_on_close)
TWO_INT(gtk_toggle_button_set_active)
TWO_TEXT(gtk_window_set_title)
TWO_TEXT(gtk_label_set_text)
TWO_TEXT(gtk_entry_set_placeholder_text)
TWO_TEXT(gtk_editable_set_text)
extern void gtk_window_set_default_size(void *, int, int);
int pbui_gtk_window_set_default_size(void *a, int b, int c) {
    gtk_window_set_default_size(a,b,c); return 0;
}

/* The renderer owns a 4097-byte allocation, including one trailing zero. */
long pbui_receive(void *buffer) {
    return recv(0, buffer, 4096, MSG_DONTWAIT);
}
long pbui_send(const char *text) {
    size_t length = strnlen(text,4097);
    if (length > 4096) return -1;
    return send(0,text,length,MSG_DONTWAIT|MSG_NOSIGNAL);
}
const char *pbui_text(const char *buffer) { return buffer; }
