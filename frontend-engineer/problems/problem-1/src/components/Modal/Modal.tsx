import React from "react";
import styles from "./Modal.module.css";
import clsx from "clsx";

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  children: React.ReactNode;
  placement?: "top" | "middle" | "bottom";
  align?: "start" | "middle" | "end";
  title?: string;
  className?: string;
}
/**
 * Reusable and accessible Modal component.
 * Supports ARIA attributes, focus trap, Escape key closing, initial focus, and restoring focus after close.
 *
 * @example Basic usage:
 * ```tsx
 * const [isOpen, setIsOpen] = useState(false);
 * <button onClick={() => setIsOpen(true)}>Open Modal</button>
 * <Modal isOpen={isOpen} onClose={() => setIsOpen(false)} title="Hello Modal">
 *   <p>This is modal content</p>
 * </Modal>
 * ```
 *
 * @example With different placement and alignment:
 * ```tsx
 * <Modal isOpen={true} onClose={() => {}} placement="top" align="end" title="Top Right Modal">
 *   <p>Content aligned top-end</p>
 * </Modal>
 * ```
 *
 * @example Modal with form elements (focus trap):
 * ```tsx
 * <Modal isOpen={true} onClose={() => {}} title="Form Modal">
 *   <input placeholder="Username" />
 *   <input placeholder="Password" type="password" />
 *   <button>Submit</button>
 * </Modal>
 * ```
 */

const Modal = ({
  isOpen = false,
  className,
  onClose,
  children,
  placement = "middle",
  align = "middle",
  title = "Dialog window",
}: ModalProps) => {
  const titleId = React.useId();
  const modalRef = React.useRef<HTMLDivElement | null>(null);
  const lastFocusedElementRef = React.useRef<HTMLElement | null>(null);

  // ✅ Save last focused element before modal opens
  React.useEffect(() => {
    if (isOpen) {
      lastFocusedElementRef.current = document.activeElement as HTMLElement;
    }
  }, [isOpen]);

  // ✅ Handle Escape key
  React.useEffect(() => {
    if (!isOpen) return;

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        onClose();
      }

      // ✅ Focus trap
      if (e.key === "Tab" && modalRef.current) {
        const focusableElements =
          modalRef.current.querySelectorAll<HTMLElement>(
            'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
          );
        const first = focusableElements[0];
        const last = focusableElements[focusableElements.length - 1];

        if (focusableElements.length > 0) {
          if (e.shiftKey && document.activeElement === first) {
            e.preventDefault();
            last.focus();
          } else if (!e.shiftKey && document.activeElement === last) {
            e.preventDefault();
            first.focus();
          }
        }
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen, onClose]);

  // ✅ Move focus to first focusable element when opened
  React.useEffect(() => {
    if (isOpen && modalRef.current) {
      const focusableElements = modalRef.current.querySelectorAll<HTMLElement>(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
      );
      if (focusableElements.length > 0) {
        focusableElements[0].focus();
      } else {
        modalRef.current.focus();
      }
    }
  }, [isOpen]);

  // ✅ Restore focus to the opener when modal closes
  React.useEffect(() => {
    if (!isOpen && lastFocusedElementRef.current) {
      lastFocusedElementRef.current.focus();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div
        ref={modalRef}
        className={clsx(
          styles.modal,
          styles[`modal-${placement}`],
          styles[`modal-${align}`],
          className
        )}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        onClick={(e) => e.stopPropagation()}
        tabIndex={-1} // ensure container can be focused if needed
      >
        {/* Screen reader title */}
        <h2 id={titleId} className={styles.visuallyHidden}>
          {title}
        </h2>

        {/* Close button */}
        <button
          type="button"
          className={styles.closeButton}
          onClick={onClose}
          aria-label="Close modal"
        >
          x
        </button>

        {children}
      </div>
    </div>
  );
};

export default Modal;
