import { money } from '../../lib/format';
import { SectionHeading } from '../ui/SectionHeading';
import { Card } from '../ui/Card';

export function BudgetSection({ result, trip }) {
  const recommendations = result?.recommendations || {};
  const analysis =
    result?.budget_analysis ||
    result?.analysis ||
    recommendations?.budget_analysis ||
    {};

  const budget =
    analysis?.maximum_budget ??
    recommendations?.max_budget ??
    result?.max_budget ??
    trip.max_budget;

  const total = analysis?.total_cost ?? result?.total_cost;
  const remaining = analysis?.remaining_budget;
  const expenses = analysis?.known_quoted_expenses || [];
  const reasoning =
    recommendations?.recommendation_reasoning ||
    recommendations?.reasoning ||
    result?.recommendation_reasoning;

  const warnings = [
    ...(Array.isArray(recommendations?.warnings) ? recommendations.warnings : []),
    ...(Array.isArray(analysis?.missing_information) ? analysis.missing_information : []),
  ];

  return (
    <section id="budget" className="result-section section-anchor">
      <div className="result-section-inner">
        <SectionHeading
          eyebrow="Plan your spending"
          title="Budget overview"
          subtitle="A clear view of your budget and the costs currently available."
        />

        <div className="budget-overview">
          <article className="budget-stat">
            <small>Your budget</small>
            <strong>{budget != null ? money(budget) : 'Not provided'}</strong>
          </article>

          <article className="budget-stat">
            <small>Estimated trip cost</small>
            <strong>{total != null ? money(total) : 'Not yet available'}</strong>
          </article>

          {remaining != null && (
            <article className="budget-stat">
              <small>Remaining budget</small>
              <strong>{money(remaining)}</strong>
            </article>
          )}
        </div>

        {expenses.length > 0 && (
          <Card className="budget-details-card">
            <h4>Known quoted expenses</h4>
            <div className="expense-list">
              {expenses.map((expense, index) => (
                <div key={`${expense.description}-${index}`} className="expense-item">
                  <span>{expense.description || 'Expense'}</span>
                  <strong>{money(expense.amount)}</strong>
                </div>
              ))}
            </div>
          </Card>
        )}

        {reasoning && (
          <Card className="budget-reasoning-card">
            <h4>Budget recommendation</h4>
            <p>{reasoning}</p>
          </Card>
        )}

        {warnings.length > 0 && (
          <div className="budget-notice">
            <strong>Important information</strong>
            <ul>
              {[...new Set(warnings)].map((warning, index) => (
                <li key={index}>{warning}</li>
              ))}
            </ul>
          </div>
        )}

        {total == null && (
          <div className="empty-state">
            <p>
              A complete trip total is not available yet because some costs or fare
              details have not been confirmed. No estimated total has been invented.
            </p>
          </div>
        )}

        <a href="#top" className="back-to-top">
          Back to top ↑
        </a>
      </div>
    </section>
  );
}
