import argparse
import logging

from app.agents.helpdesk_agent import create_helpdesk_agent
from app.cli import invoke_helpdesk, print_agent_result, run_interactive_cli
from app.core.exceptions import DecisionFlowError
from app.core.logging import setup_logging
from app.models.chat import create_chat_model
from app.schemas.helpdesk_context import HelpdeskContext


def _parse_args() -> argparse.Namespace:
    """解析 CLI 参数；API 层将来可以替换这个入口。"""

    parser = argparse.ArgumentParser(
        description="基于 LangChain 1.x 的企业 IT 服务台助手"
    )
    parser.add_argument(
        "--message",
        help="执行一条消息后退出；不提供时进入交互模式",
    )
    parser.add_argument("--employee-id", default="E10086")
    parser.add_argument("--employee-name", default="小明")
    parser.add_argument("--department", default="研发部")
    parser.add_argument("--office", default="上海办公室")
    parser.add_argument("--thread-id", default="helpdesk-demo")
    return parser.parse_args()


def main() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)
    args = _parse_args()

    # Context 是应用程序掌握的可信数据，不要求模型从文本中解析员工编号。
    context = HelpdeskContext(
        employee_id=args.employee_id,
        employee_name=args.employee_name,
        department=args.department,
        office=args.office,
    )

    try:
        model = create_chat_model()
        agent = create_helpdesk_agent(model)

        if args.message:
            result = invoke_helpdesk(
                agent,
                user_message=args.message,
                context=context,
                thread_id=args.thread_id,
                allow_review=False,
            )
            print_agent_result(result)
        else:
            run_interactive_cli(agent, context=context)

    except DecisionFlowError as exc:
        logger.exception(
            "应用启动失败：code=%s, retryable=%s",
            exc.code.value,
            exc.retryable,
        )
        raise


if __name__ == "__main__":
    main()
