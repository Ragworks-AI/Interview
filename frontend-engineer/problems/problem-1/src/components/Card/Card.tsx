import React from "react";
import clsx from "clsx";
import styles from "./Card.module.css";

/**
 * Props for the Card component.
 */
interface CardProps {
  /** Content of the card */
  children: React.ReactNode;
  /** Custom CSS class name */
  className?: string;
  /** Border style of the card */
  border?: "solid" | "dash";
  /** Card size */
  size?: "extra-small" | "small" | "medium" | "large" | "extra-large";
  /** Layout with image on the side */
  side?: boolean;
  /** Display card as full background image */
  imageFull?: boolean;
}
/**
 * Reusable and accessible Card component.
 * Supports title, body, actions, images, borders, and different sizes.
 *
 * @example Basic usage:
 * ```tsx
 * <Card>
 *   <CardTitle>Card Title</CardTitle>
 *   <CardBody>Card body content goes here.</CardBody>
 *   <CardActions>
 *     <button>Save</button>
 *     <button>Cancel</button>
 *   </CardActions>
 * </Card>
 * ```
 *
 * @example With border and size:
 * ```tsx
 * <Card size="small" border="solid">
 *   <CardTitle>Profile</CardTitle>
 *   <CardBody>Short profile description.</CardBody>
 * </Card>
 * ```
 *
 * @example Side layout with image:
 * ```tsx
 * <Card side>
 *   <CardImage src="/photo.jpg" alt="Example image" />
 *   <CardBody>Main content next to image</CardBody>
 * </Card>
 * ```
 *
 * @example Full background image card:
 * ```tsx
 * <Card imageFull>
 *   <CardBody>Text over full background image</CardBody>
 * </Card>
 * ```
 */

const Card = ({
  children,
  className,
  border,
  size = "medium",
  side = false,
  imageFull = false,
}: CardProps) => {
  return (
    <div
      className={clsx(
        styles.card,
        border === "solid" && styles.cardBorder,
        border === "dash" && styles.cardDash,
        styles[`card-${size}`],
        side && styles.cardSide,
        imageFull && styles.imageFull,
        className
      )}
    >
      {children}
    </div>
  );
};

/**
 * Title section for Card.
 *
 * @example
 * ```tsx
 * <CardTitle>Profile</CardTitle>
 * ```
 */
export const CardTitle = ({ children }: { children: React.ReactNode }) => (
  <div className={styles.cardTitle}>{children}</div>
);

/**
 * Body/content section for Card.
 *
 * @example
 * ```tsx
 * <CardBody>Main content goes here.</CardBody>
 * ```
 */
export const CardBody = ({ children }: { children: React.ReactNode }) => (
  <div className={styles.cardBody}>{children}</div>
);

/**
 * Footer section for Card actions (e.g., buttons).
 *
 * @example
 * ```tsx
 * <CardActions>
 *   <Button>Save</Button>
 *   <Button variant="secondary">Cancel</Button>
 * </CardActions>
 * ```
 */
export const CardActions = ({ children }: { children: React.ReactNode }) => (
  <div className={styles.cardActions}>{children}</div>
);

/**
 * Image section for Card.
 *
 * @example
 * ```tsx
 * <CardImage src="/photo.jpg" alt="Example image" />
 * ```
 */
export const CardImage = ({ src, alt }: { src: string; alt?: string }) => (
  <figure className={styles.cardImage}>
    <img src={src} alt={alt} />
  </figure>
);

export default Card;
