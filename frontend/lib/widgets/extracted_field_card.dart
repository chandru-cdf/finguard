import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../theme/colors.dart';

/// Reusable Extracted Field UI Widget with inline editing, copy action, and status badge
class ExtractedFieldCard extends StatefulWidget {
  final String label;
  final String value;
  final IconData icon;
  final bool isEditing;
  final bool isNumeric;
  final ValueChanged<String>? onChanged;

  const ExtractedFieldCard({
    super.key,
    required this.label,
    required this.value,
    required this.icon,
    this.isEditing = false,
    this.isNumeric = false,
    this.onChanged,
  });

  @override
  State<ExtractedFieldCard> createState() => _ExtractedFieldCardState();
}

class _ExtractedFieldCardState extends State<ExtractedFieldCard> {
  late TextEditingController _controller;

  @override
  void initState() {
    super.initState();
    _controller = TextEditingController(text: widget.value == 'Not Found' ? '' : widget.value);
  }

  @override
  void didUpdateWidget(covariant ExtractedFieldCard oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.value != widget.value && !_controller.text.endsWith(widget.value)) {
      _controller.text = widget.value == 'Not Found' ? '' : widget.value;
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  bool get isNotFound => widget.value == 'Not Found' || widget.value.trim().isEmpty;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(
          color: isNotFound
              ? (isDark ? Colors.amber.shade900.withValues(alpha: 0.3) : Colors.amber.shade200)
              : (isDark ? AppColors.darkBorder : AppColors.border),
          width: isNotFound ? 1.5 : 1,
        ),

        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: isDark ? 0.2 : 0.03),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Field Icon Box
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: isNotFound
                  ? Colors.amber.withValues(alpha: 0.15)
                  : AppColors.primary.withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(
              widget.icon,
              size: 20,
              color: isNotFound ? Colors.amber.shade800 : AppColors.primary,
            ),
          ),
          const SizedBox(width: 14),

          // Label and Value Input / Text
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(
                      widget.label,
                      style: TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: isDark ? AppColors.textMuted : AppColors.textSecondary,
                        letterSpacing: 0.2,
                      ),
                    ),
                    if (isNotFound && !widget.isEditing)
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                        decoration: BoxDecoration(
                          color: Colors.amber.withValues(alpha: 0.2),
                          borderRadius: BorderRadius.circular(6),
                        ),
                        child: Text(
                          'Missing',
                          style: TextStyle(
                            fontSize: 10,
                            fontWeight: FontWeight.w700,
                            color: Colors.amber.shade900,
                          ),
                        ),
                      ),
                  ],
                ),
                const SizedBox(height: 4),

                if (widget.isEditing)
                  TextFormField(
                    controller: _controller,
                    keyboardType: widget.isNumeric ? TextInputType.number : TextInputType.text,
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w700,
                      color: isDark ? Colors.white : AppColors.textPrimary,
                    ),
                    decoration: InputDecoration(
                      isDense: true,
                      contentPadding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
                      hintText: 'Enter ${widget.label}',
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(8),
                        borderSide: BorderSide(color: AppColors.primary.withValues(alpha: 0.5)),
                      ),
                    ),
                    onChanged: (val) {
                      if (widget.onChanged != null) {
                        widget.onChanged!(val);
                      }
                    },
                  )
                else
                  SelectableText(
                    widget.value,
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w700,
                      color: isNotFound
                          ? (isDark ? Colors.amber.shade300 : Colors.amber.shade900)
                          : (isDark ? Colors.white : AppColors.textPrimary),
                    ),
                  ),
              ],
            ),
          ),

          // Copy Action Button
          if (!widget.isEditing && !isNotFound)
            IconButton(
              icon: const Icon(Icons.copy_rounded, size: 18),
              color: isDark ? AppColors.textMuted : AppColors.textSecondary,
              tooltip: 'Copy field text',
              onPressed: () {
                Clipboard.setData(ClipboardData(text: widget.value));
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(
                    content: Text('${widget.label} copied to clipboard!'),
                    duration: const Duration(seconds: 2),
                    behavior: SnackBarBehavior.floating,
                  ),
                );
              },
            ),
        ],
      ),
    );
  }
}
