import { cn } from '~/lib/utils';

interface CardProps {
  title: string;
  description: string;
  imageUrl?: string;
}

export function Card({ title, description, imageUrl }: CardProps) {
  return (
    <div className="@container rounded-card border border-muted/20 bg-surface p-4 shadow-sm">
      <div className="flex flex-col gap-4 @md:flex-row @md:items-center">
        {imageUrl && (
          <img
            src={imageUrl}
            alt={title}
            className="h-16 w-16 shrink-0 rounded-lg object-cover @md:h-20 @md:w-20"
          />
        )}
        <div className="flex flex-col gap-1">
          <h3 className="text-lg font-semibold text-ink">{title}</h3>
          <p className="text-sm leading-relaxed text-muted">{description}</p>
        </div>
      </div>
    </div>
  );
}
