import aws_cdk as core
import aws_cdk.assertions as assertions

from template_private_api.template_private_api_stack import TemplatePrivateApiStack

# example tests. To run these tests, uncomment this file along with the example
# resource in template_private_api/template_private_api_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = TemplatePrivateApiStack(app, "template-private-api")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
